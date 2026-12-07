# 산출물 2. RAG 아키텍처 설계서

## 문서 관리

| 항목 | 내용 |
|---|---|
| 프로젝트 | ConnectJob |
| 산출물 번호 | 2번 |
| 문서 버전 | v1.3 |
| 문서 상태 | 최종 RAG 설계서 |
| 작성 기준일 | 2026-12-07 |
| 기준 요구사항 | `docs/ConnectJob_PRD.md` |
| 작성 목적 | 채용공고의 수집·정규화·청킹·임베딩·벡터 검색 구조 정의 |

> 본 문서는 ConnectJob의 채용공고 RAG 기능만을 대상으로 한다. 기업 분석, 웹 검색, 전체 오케스트레이터의 상세 설계는 산출물 1과 실행 결과서에서 관리한다.

## 1. RAG 개요

채용공고 RAG는 공고 원문을 검색 가능한 문서로 가공하고, 사용자의 자연어 조건과 의미적으로 유사한 공고를 찾아 추천하는 기능이다.

### 1.1 설계 목표

- DB의 채용공고 레코드에서 원문 본문과 검색용 Metadata를 분리한다.
- `body` 필드를 검색용 본문으로 사용하고 구조화 필드를 Metadata로 활용한다.
- 본문을 의미 단위로 나누고 임베딩해 자연어 검색을 지원한다.
- 직무·경력·지역·고용형태·모집 상태 필터와 Vector Search를 함께 사용한다.
- 동일 공고의 중복 적재와 불필요한 재임베딩을 방지한다.
- 추천 결과에 원문 링크, 유사도, 추천 근거, Mock 여부를 포함한다.

### 1.2 현재 구현 범위

| 영역 | 현재 상태 |
|---|---|
| 입력 | `jobs` 테이블의 채용공고 레코드 |
| 정규화 | DB 레코드의 `body`와 구조화 필드 정리 |
| 청킹 | 제목·업무·자격요건 등 의미 단위 분할 구조 |
| 임베딩 | `text-embedding-3-small`을 공고 청크와 질의에 동일하게 적용 |
| 저장 | 원본 `jobs` 조회 및 `job_chunks` 벡터 저장 구조 |
| 검색 | Metadata 필터 + Vector Search 흐름 |
| 현재 실행 확인 | BE3 검색 Tool 호출 및 교육용 Mock 공고 5건 반환 확인 |
| 적재·벡터 경로 | HTML 정규화·청킹·OpenAI 임베딩·PostgreSQL Upsert 노드 구성 |

현재 n8n 실행에서 BE3는 `workflow_id=BE3-AGENT`로 호출되었고, `job_recommendation.module_status=SEARCHED`, `jobs` 5건, `evidence` 5건을 반환했다. 검색 결과는 교육용 Mock 공고이며 실제 채용 여부와 무관하다.

## 2. RAG 아키텍처

```mermaid
flowchart TB
    A[(jobs 테이블)] --> B[공고 레코드 조회]
    B --> C[body 본문 및 Metadata 정리]
    C --> D[의미 단위 청킹]
    D --> E[임베딩 생성]
    E --> F[(Supabase PostgreSQL + pgvector)]

    Q[사용자 자연어 질의] --> QF[직무·경력·지역·상태 필터 추출]
    Q --> QE[질의 임베딩]
    QF --> S[Metadata 필터 + Vector Search]
    QE --> S
    F --> S
    S --> R[공고 단위 병합 및 추천 근거 생성]
    R --> O[공고 추천 결과]
```

### 2.1 데이터 흐름

| 단계 | 처리 내용 | 결과 |
|---:|---|---|
| 1 | `jobs` 테이블에서 공고 레코드 조회 | 원본 공고 레코드 |
| 2 | `body` 본문과 구조화 필드 정리 | 검색용 공고 데이터 |
| 3 | 제목·업무·자격요건 등 의미 단위 분할 | 공고 청크 |
| 4 | 청크를 벡터로 변환 | 임베딩 벡터 |
| 5 | 공고와 청크 저장 | 검색 가능한 데이터 |
| 6 | Metadata 조건으로 1차 필터링 | 검색 대상 청크 |
| 7 | 질의 벡터와 유사도 비교 | 후보 청크 |
| 8 | 같은 공고의 청크 병합 | 최종 추천 공고 |

## 3. DB 입력 및 정규화

### 3.1 입력 원칙

- RAG는 `jobs` 테이블에 저장된 채용공고 레코드를 읽어 처리한다.
- `body`는 임베딩과 검색에 사용하는 대표 본문이다.
- `job_category`, `experience_type`, `region`, `employment_type`, `status`는 Metadata 필터에 사용한다.
- `required_skills`, `preferred_skills`, `benefits`는 본문 보강 및 추천 근거 생성에 사용한다.
- `is_synthetic=true`인 레코드는 교육용 가상 공고로 구분한다.
- `generation_run_key`와 `company_posting_group_key`는 생성 배치와 기업별 공고 묶음 추적에 사용한다.
- 원문 링크는 `source_url`에 보존하고, `content_hash`로 변경 여부를 판단한다.

### 3.2 정규화 결과

| 구분 | 추출 필드 |
|---|---|
| 식별 | `job_id`, `company_id`, `company_name` |
| 생성·그룹 추적 | `generation_run_key`, `company_posting_group_key` |
| 공고 기본정보 | `title`, `job_category`, `company_name` |
| 근무 조건 | `region`, `employment_type`, `headcount`, `salary_text` |
| 경력 조건 | `experience_type`, `experience_min` |
| 모집 상태 | `status`, `posted_at`, `closes_at`, `source_updated_at` |
| 원문 추적 | `source_url`, `is_synthetic`, `content_hash` |
| 검색 보강 필드 | `required_skills`, `preferred_skills`, `benefits` |
| 검색 본문 | `body` |

### 3.3 DB 입력 레코드 예시

아래와 같은 `jobs` 레코드를 조회한 뒤 `body`와 Metadata를 RAG 입력으로 사용한다.

```json
{
  "job_id": "JOB-initial-2026-12-07-22ad1c21-1",
  "company_id": "22ad1c21-d7f6-43be-b90e-68571c9b2b4f",
  "generation_run_key": "initial-2026-12-07",
  "company_posting_group_key": "COMPANY-initial-2026-12-07-22ad1c21-d7f6-43be-b90e-68571c9b2b4f",
  "company_name": "대일산업홀딩스(주)",
  "title": "대일산업홀딩스(주) 데이터·AI 채용",
  "body": "교육용 가상 채용공고입니다. 실제 채용 여부와 무관하며 입사지원 기능을 제공하지 않습니다.\\n기업명: 대일산업홀딩스(주)\\n직무 분야: 데이터·AI\\n주요 업무: 데이터·AI 관련 업무를 수행하고 내부 협업과 데이터 기반 개선을 담당합니다.\\n필수 기술·역량: pandas, Python, 통계 분석\\n우대 기술·역량: Power BI, scikit-learn\\n자격 요건: 신입 지원 가능, 기본적인 문제 해결 능력과 협업 역량을 갖춘 분\\n근무 지역: 서울특별시 중구 남대문로1가 18\\n고용 형태: 인턴\\n모집 인원: 1명\\n복지·우대사항: 컨퍼런스 참가 지원, 데이터 교육 지원\\n기업 업종 코드: 미상\\n기업 소개: 기업 기본정보를 바탕으로 생성된 교육용 설명입니다.",
  "job_category": "데이터·AI",
  "industry_code": null,
  "region": "서울특별시 중구 남대문로1가 18",
  "experience_type": "신입",
  "experience_min": 0,
  "employment_type": "인턴",
  "headcount": 1,
  "salary_text": "회사 내규에 따름",
  "status": "open",
  "posted_at": "2026-11-24T00:00:00.000Z",
  "closes_at": "2026-12-30T00:00:00.000Z",
  "source_updated_at": "2026-11-24T00:00:00.000Z",
  "crawled_at": null,
  "content_hash": "2456470896",
  "source_url": "http://localhost:8000/jobs/JOB-initial-2026-12-07-22ad1c21-1.html",
  "is_synthetic": true,
  "required_skills": ["pandas", "Python", "통계 분석"],
  "preferred_skills": ["Power BI", "scikit-learn"],
  "benefits": ["컨퍼런스 참가 지원", "데이터 교육 지원"],
  "created_at": "2026-12-06T15:26:29.420Z",
  "updated_at": "2026-12-06T15:26:29.420Z"
}
```

## 4. 데이터 모델

### 4.1 `jobs`

| 컬럼 | 설명 | 필수 여부 |
|---|---|---:|
| `job_id` | 공고 논리 식별자 | 필수 |
| `company_id` | 기업 식별자 | 필수 |
| `generation_run_key` | 생성 배치 식별자 | 권장 |
| `company_posting_group_key` | 기업별 공고 묶음 식별자 | 권장 |
| `company_name` | 기업명 | 필수 |
| `title` | 공고 제목 | 필수 |
| `body` | RAG 임베딩·검색 대상 본문 | 필수 |
| `job_category` | 직무 분야 | 필수 |
| `industry_code` | 기업 업종 코드 | 선택 |
| `region` | 근무 지역 | 필수 |
| `experience_type` | 신입·경력 구분 | 필수 |
| `experience_min` | 최소 경력 연수 | 선택 |
| `employment_type` | 고용 형태 | 필수 |
| `headcount` | 모집 인원 | 선택 |
| `salary_text` | 급여 안내 문구 | 선택 |
| `status` | `open`, `closed` 등 모집 상태 | 필수 |
| `posted_at` | 게시일 | 필수 |
| `closes_at` | 마감일 | 권장 |
| `source_updated_at` | 원천 데이터 수정 시각 | 선택 |
| `crawled_at` | 수집 시각 | 선택 |
| `source_url` | 원문 링크 | 필수 |
| `is_synthetic` | 교육용 가상 데이터 여부 | 필수 |
| `content_hash` | 정규화 본문 해시 | 필수 |
| `required_skills` | 필수 기술·역량 배열 | 권장 |
| `preferred_skills` | 우대 기술·역량 배열 | 권장 |
| `benefits` | 복지·우대사항 배열 | 선택 |
| `created_at` / `updated_at` | 생성·수정 시각 | 필수 |

### 4.2 `job_chunks`

| 컬럼 | 설명 | 필수 여부 |
|---|---|---:|
| `chunk_id` | 청크 식별자 | 필수 |
| `job_id` | 원본 공고 식별자 | 필수 |
| `chunk_index` | 공고 내 청크 순서 | 필수 |
| `content` | 정규화된 청크 본문 | 필수 |
| `embedding` | pgvector 벡터 | 필수 |
| `embedding_model` | 사용 모델명 | 필수 |
| `embedding_dim` | 벡터 차원 | 필수 |
| `content_hash` | 청크 본문 해시 | 필수 |
| `created_at` | 생성 시각 | 필수 |

## 5. DB 조회 및 중복·변경·마감 처리

- RAG 실행 시 `status=open`인 공고를 기본 조회 대상으로 삼는다.
- `job_category`, `region`, `experience_type`, `employment_type` 조건이 있으면 DB 조회 단계에서 우선 필터링한다.
- 동일 `job_id`는 신규 공고로 중복 생성하지 않는다.
- 정규화된 본문의 `content_hash`가 같으면 재임베딩하지 않는다.
- `content_hash`가 다르면 변경 공고로 판단해 청크와 임베딩을 갱신한다.
- `status=closed` 또는 `closes_at`이 지난 공고는 보존하되 기본 검색 대상에서 제외한다.
- 삭제보다 상태 변경을 우선해 공고 이력을 보존한다.

## 6. 청킹 및 임베딩 정책

| 항목 | 설계 기준 | 현재 상태 |
|---|---|---|
| 청크 단위 | 제목·업무·자격요건·우대사항·복지 등 의미 단위 우선 | 구조 반영 |
| 청킹 사이즈 | 청크당 최대 500자 | 확정 적용 |
| Overlap | 청크 간 80자 중복 | 확정 적용 |
| 임베딩 모델 | `body` 청크와 질의에 동일 모델 적용 | `text-embedding-3-small` 확정 |
| 벡터 차원 | 임베딩 모델 출력 차원과 동일 | 1,536차원 적용 |
| 차원 오류 | 적재·검색에서 제외하고 오류 기록 | 오류 코드 정의 |

### 6.1 확정 RAG 설정값

| 설정 항목 | 확정값 |
|---|---|
| 임베딩 모델 | `text-embedding-3-small` |
| 벡터 차원 | 1,536차원 |
| 청킹 사이즈 | 500자 |
| 오버랩 사이즈 | 80자 |

공고 `body`를 의미 단위로 분할한 뒤 최대 500자 단위로 청킹하고, 인접 청크 사이에 80자를 중복한다. 공고 청크와 사용자 질의에는 `text-embedding-3-small`을 동일하게 적용하며, 벡터는 1,536차원으로 저장한다.

임베딩 모델이 변경되면 기존 벡터와 차원이 달라질 수 있으므로 `embedding_model`과 `embedding_dim`을 함께 저장한다.

## 7. 검색 및 추천

1. 자연어 질의에서 직무·경력·지역·고용형태·모집 상태를 추출한다.
2. 마감 공고와 필수 Metadata 누락 공고를 제외한다.
3. Metadata 조건을 만족하는 청크를 대상으로 질의 임베딩과 Vector Search를 수행한다.
4. 같은 공고의 여러 청크 결과를 공고 단위로 병합한다.
5. `top_k`, 유사도, 추천 근거, 원문 링크를 반환한다.

### 7.1 추천 결과 형식

```json
{
  "job_id": "JOB-001",
  "title": "백엔드 개발자",
  "company_name": "가상기업 A",
  "similarity": 0.82,
  "reason": ["경력 조건 일치", "Java/Spring 기술 요구사항 일치"],
  "source_url": "https://example.com/jobs/JOB-001",
  "is_synthetic": true
}
```

## 8. 오류 처리

| 상황 | 처리 기준 | 오류 코드 |
|---|---|---|
| 필수 Metadata 누락 | 적재 전 제외하고 원인 기록 | `VALIDATION_ERROR` |
| 임베딩 API timeout | 재시도 가능 여부와 함께 실패 반환 | `UPSTREAM_TIMEOUT` |
| 임베딩 차원 불일치 | 적재·검색에서 제외 | `EMBEDDING_DIMENSION_ERROR` |
| Vector Search 결과 없음 | 빈 결과와 검색 조건 반환 | `NO_RESULT` |
| DB 저장 실패 | 저장 대상과 원인 반환 | `DB_CONSTRAINT_ERROR` |

## 9. 품질 확인 기준

| 지표 | 의미 |
|---|---|
| Recall@K | 기대 공고가 상위 K개에 포함되는 비율 |
| Precision@K | 상위 K개 중 적합 공고 비율 |
| 중복 적재율 | 동일 공고가 중복 생성된 비율 |
| 마감 제외율 | 마감 공고가 검색에서 제외되는 비율 |
| 차원 오류 건수 | 임베딩 차원 불일치 건수 |
| 근거 반환율 | 추천 결과에 근거와 링크가 포함된 비율 |

현재 BE3 검색 경로는 PostgreSQL의 `search_jobs`와 `job_chunks`를 기준으로 실행되며, 질의 임베딩과 Metadata 필터를 결합해 공고 단위 결과를 반환한다. 적재 경로에는 `text-embedding-3-small` 임베딩 생성과 `job_chunks` Upsert 노드가 구성되어 있다. 위 품질 지표는 실행 결과가 누적되면 동일한 응답 구조를 기준으로 산정한다.

## 10. 적용 범위 및 제한사항

- `is_synthetic=true` 데이터는 교육용 구조 설명에 사용하며 실제 운영 공고와 구분한다.
- 현재 확인된 범위는 `search_jobs`·`job_chunks` 조회, `body` 정리, Metadata 필터, 청킹, 임베딩 생성, PostgreSQL Upsert, Vector Search 및 공통 응답 구조다.
- 임베딩 생성과 적재 실행은 n8n의 OpenAI·PostgreSQL Credential과 `vector(1536)` 스키마가 필요하다. Credential 값은 문서에 기록하지 않는다.
- API Key, DB 비밀번호, Credential 값은 문서와 Workflow JSON에 기록하지 않는다.

## 부록 A. 관련 파일

- RAG Workflow: `workflows/agents/be3-job-rag-agent.json`
- Mock 공고 데이터: `mock/`
- 실행 결과: `docs/03_Workflow_Execution_Result_Draft.md`
