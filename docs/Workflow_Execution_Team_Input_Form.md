# ConnectJob 팀원 실행 기록 양식

## 사용 안내

이 문서는 팀원이 n8n 워크플로우를 직접 실행하면서 결과를 기록하기 위한 전달용 양식이다. 아래 실행 케이스를 순서대로 수행하고, 케이스별 기록표를 복사해 실제 값으로 작성한다.

작성일: `2026-12-07`  
작성자: `이름`

## 1. 실행 기본 정보

| 항목 | 입력 값 |
|---|---|
| 케이스 ID | `T-___` |
| 실행 일시 | `YYYY-MM-DD HH:mm` |
| 실행자 | 이름 |
| 실행 환경 | 로컬 n8n / URL |
| 실행 Workflow | Workflow 이름 / ID |
| n8n Execution ID | 입력 |
| 사용자 입력 | 질문 원문 |
| Credential 상태 | 연결됨 / 오류 / 미사용 |
| 화면 캡처 경로 | `docs/evidence/03/파일명.png` |
| 결과 JSON 경로 | `docs/evidence/03/파일명.json` |

## 2. 실행 결과 기록

| 확인 필드 | 실제 값 |
|---|---|
| `ok` | `true` / `false` |
| `trace_id` | 입력 |
| `request_id` | 입력 |
| `workflow_id` | 입력 |
| `operation` | `company_lookup` / `search` 등 |
| `data` | 핵심 결과 요약 또는 JSON 경로 |
| `warnings` | 입력 |
| `evidence` | 제목·URL·출처 요약 |
| `error.code` | `null` 또는 오류 코드 |
| `error.message` | 입력 |
| `metrics.duration_ms` | 입력 |
| 결과 건수 | 입력 |
| 최종 상태 | `확인 완료` / `범위 제한` / `오류` |

## 3. 호출 흐름 기록

| 순서 | 노드 또는 Workflow | 호출 여부 | 실제 결과 |
|---:|---|---|---|
| 1 | BE1 질의 오케스트레이터 | 예 / 아니오 | 입력 정규화·의도 분류 결과 |
| 2 | Tavily 웹 검색 | 예 / 아니오 | 검색 결과·출처 URL |
| 3 | BE2 기업 분석 | 예 / 아니오 | 기업 정보 또는 제한사항 |
| 4 | BE3 채용공고 RAG | 예 / 아니오 | 공고·청크·유사도 또는 제한사항 |
| 5 | 결과 통합 | 예 / 아니오 | 최종 응답 |

## 4. 실행 케이스

| ID | 목적 | 입력 예시 | 기대 호출 | 확인할 값 |
|---|---|---|---|---|
| T-001 | Tavily 웹 검색 및 출처 반환 | `유비파이 기업 소개와 주요 사업을 웹 검색해서 출처와 함께 알려줘` | BE1 → Tavily | `ok=true`, `workflow_id=TAVILY-SEARCH`, `data.results`, 출처 URL, `dry_run=false` |
| T-002 | 검색 결과 없음 처리 | `존재하지 않는 가상 기업 ZZZ-999의 최신 소식을 찾아줘` | BE1 → Tavily | 빈 `results`, `NO_RESULT` 또는 제한사항, 응답 형식 유지 |
| T-003 | 기업 기본정보 조회 | `대일산업홀딩스(주) 회사 정보를 알려줘` | BE1 → BE2 | `company_id`, `company_name`, 기업 정보 또는 `MODULE_UNAVAILABLE` |
| T-004 | DB 기반 채용공고 RAG | `서울 지역 신입 데이터·AI 인턴 공고를 추천해줘` | BE1 → BE3 | `status=open` 필터, `body` 기반 결과, 직무·지역·경력 Metadata, `source_url` |
| T-005 | 기업 분석과 공고 추천 동시 호출 | `대일산업홀딩스(주)를 분석하고 지원할 만한 공고도 추천해줘` | BE1 → BE2 + BE3 | 두 Tool 호출 여부, `trace_id` 유지, 기업 결과와 공고 결과 통합 |
| T-006 | 잘못된 입력 처리 | 빈 질문 또는 `{}` | BE1 입력 정규화 | `VALIDATION_ERROR`, 오류 메시지, 비정상 종료 여부 |
| T-007 | RAG 설정값 기록 | 담당자가 확정한 설정값 입력 | BE3 RAG 구성 | 임베딩 모델, 벡터 차원, 청킹 사이즈, 오버랩 사이즈와 단위 |

## 5. RAG 전용 결과 기록

| 항목 | 실제 값 |
|---|---|
| DB 테이블 | `jobs` |
| 조회 조건 | `status`, `job_category`, `region`, `experience_type`, `employment_type` |
| 본문 필드 | `body` |
| 식별 필드 | `job_id`, `company_id`, `content_hash` |
| 교육용 데이터 필드 | `is_synthetic` |
| 임베딩 모델 | 담당자 입력 |
| 벡터 차원 | 담당자 입력 |
| 청킹 사이즈 | 담당자 입력 + 단위 |
| 오버랩 사이즈 | 담당자 입력 + 단위 |
| 검색 결과 수 | 담당자 입력 |
| 유사도 또는 거리 값 | 담당자 입력 |
| 원문 링크 | `source_url` |

## 6. 제출 전 확인

- 실행 일시와 실행자 기록
- n8n Execution ID 기록
- 입력 질문과 실제 응답 저장
- `trace_id`와 `workflow_id` 기록
- 호출된 Tool과 호출 순서 기록
- 오류 발생 시 `error.code`, `warnings` 기록
- RAG 실행 시 DB 조회 조건과 결과 건수 기록
- 임베딩 모델·차원·청킹 사이즈·오버랩 사이즈 기록
- 화면 캡처와 결과 JSON 경로 기록
- API Key와 Credential 값이 캡처에 노출되지 않았는지 확인
