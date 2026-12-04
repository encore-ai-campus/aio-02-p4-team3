# ConnectJob (커넥트잡) — 개발용 PRD

## 1. 프로젝트 개요

사용자의 자연어 질의를 받아 기업 정보·재무 정보·채용공고를 검색하고, 기업 분석과 직무 적합 공고 추천을 제공하는 n8n 기반 멀티 에이전트 서비스다.

### 목표

- n8n Hosted Chat 기반의 단일 진입점 제공
- 기업 정보 수집·분석과 채용공고 RAG 검색 제공
- BE1은 BE2·BE3 없이도 실행 가능해야 함
- 각 담당자는 Mock으로 독립 개발하고, 완료된 워크플로우만 순차 통합
- 모든 모듈은 동일한 JSON 입출력과 오류 형식을 사용

### 범위

| 항목 | 결정 사항 |
|---|---|
| Workflow | n8n |
| UI | n8n Hosted Chat |
| Database | Supabase PostgreSQL |
| Vector search | Supabase pgvector |
| Web search | Tavily Search |
| 기업·재무 데이터 | 금융위원회 기업정보 API 계열 사용 예정 |
| 채용공고 | BE2가 1회 생성한 교육용 가상 HTML/JSON |
| 배포 | 로컬 n8n 또는 Docker |
| 제외 | 별도 프론트엔드, 별도 백엔드 API 서버 |

## 2. 시스템 구조

```mermaid
flowchart LR
    U[Hosted Chat] --> C[BE1 Core Agent]
    C --> W[Tavily 기본 검색]
    C --> R[BE2 Company Research]
    C --> J[BE3 Job RAG]
    R --> DB[(Supabase PostgreSQL/pgvector)]
    J --> DB
    G[스케줄러] --> J
```

- BE1은 사용자 질의 해석, 라우팅, 응답 통합을 담당한다.
- BE2는 기업·재무 도메인과 전체 DB 스키마·권한·마이그레이션을 관리한다.
- BE2는 교육용 가상 채용공고 JSON·HTML을 초기 데이터로 1회 생성한다.
- BE3는 전달받은 채용공고의 수집·정규화·임베딩·RAG 검색을 담당한다.
- BE2와 BE3는 n8n Sub-workflow로 제공하고, BE1은 Tool 형태로 호출한다.

## 3. 역할과 책임

| 담당 | 역할 | 필수 책임 | 책임지지 않는 범위 |
|---|---|---|---|
| PM | Technical PM / Infrastructure | 전체 아키텍처, n8n 실행 환경, 공통 계약, BE1 노드 뼈대, Mock·샘플 데이터, 통합 QA | 각 BE의 세부 구현 대행 |
| BE1 | Core Agent | Hosted Chat, Core Agent, Tavily 기본 검색, 대화 메모리, BE2·BE3 호출, 최종 응답·오류 처리 | 기업 API·DB 스키마 구현, RAG 인덱싱 구현 |
| BE2 | Company Research / DB Owner | 기업·재무 API, 기업 분석, 유사 기업 검색, DB 구조·운영 결정 및 관리, 기업 데이터 적재, 교육용 가상 공고 1회 생성 | 채용공고 크롤링·RAG 구현 |
| BE3 | Job RAG | BE2가 제공한 공고의 HTML 수집·정규화, 청킹·임베딩·벡터 검색, 공고 추천 Agent | 공고 생성, DB 구조 변경, 기업·재무 API 구현 |

### 책임 경계

- DB 구조, 테이블, 인덱스, 권한, Migration과 운영 방식은 BE2가 결정하고 관리한다.
- PM과 BE1·BE3는 BE2가 제공하는 DB 사용 방식에 맞춰 연동한다.
- BE1은 확장 모듈이 없어도 기본 웹 검색 서비스가 실행되어야 한다.

## 4. PM 제공 사항

- n8n 호스트·Credential·Docker 실행 환경
- 전체 워크플로우의 노드 배치, 연결 관계, 입력·출력 위치
- BE1 Main Workflow 기본 템플릿
- 공통 JSON 계약과 오류 코드
- BE2·BE3용 Mock Sub-workflow
- 기업 Mock JSON, 채용공고 HTML 샘플, 테스트 질의
- 통합 테스트와 최종 검수 기준

PM이 제공하는 노드 뼈대의 내부 설정, 프롬프트, 매핑, API 연동, 오류 수정은 각 BE가 구현한다.

## 5. n8n 워크플로우 요구사항

### 5.1 BE1 — Main Core Workflow

필수 노드 구성:

1. `Chat Trigger` — Hosted Chat 입력
2. `Set` 또는 `Code` — 입력 정규화 및 `trace_id` 생성
3. `AI Agent` — 의도 분류, Tool 선택, 응답 정책
4. `Chat Model` — LLM 연결
5. `Simple Memory` — 세션별 대화 기억
6. `Tavily Search` — 기본 기업·뉴스 검색
7. `Company Agent Tool` — BE2 Sub-workflow 호출
8. `Job RAG Tool` — BE3 Sub-workflow 호출
9. `Code` 또는 `Set` — 결과 통합, 출처·경고 정리
10. `Respond to Chat` — 최종 응답

라우팅 기준:

| 사용자 요청 | 호출 대상 |
|---|---|
| 기본 기업정보·최근 뉴스 | Tavily |
| 공식 기업정보·재무 분석 | BE2 |
| 유사 기업·기업 비교 | BE2 |
| 채용공고 검색·추천 | BE3 |
| 기업 + 채용공고 복합 분석 | BE2 + BE3 |

BE2가 미연동·실패하면 Tavily 결과와 한계를 반환한다. BE3가 미연동·실패하면 채용공고 기능의 제한을 명시한다.

### 5.2 BE2 — Company Research Workflows

필수 Sub-workflow:

- `BE2-AGENT`: 기업 조회·분석·유사 기업 검색
- `COMPANY-COLLECT`: 기업 기본정보 수집·정규화·저장
- `FINANCIAL-COLLECT`: 재무정보 수집·정규화·저장

필수 기능:

- 기업 식별자 기준 중복 방지
- 재무 기준일·금액 단위 보존
- 매출액·영업이익 등 파생 지표 계산은 SQL/Code로 수행
- LLM은 계산 결과의 해석과 설명에 사용
- API 오류·결과 없음·중복 데이터 처리
- 조회 결과에 출처와 기준일 포함

### 5.3 BE3 — Job RAG Workflows

필수 Sub-workflow:

- `BE3-AGENT`: 자연어 공고 검색·추천
- `JOB-CRAWL-INGEST`: HTML 수집·정규화·청킹·임베딩·적재
- `JOB-SEARCH`: Metadata 필터 + Vector Search

교육용 가상 공고 JSON·HTML은 BE2가 초기 데이터 준비 단계에서 1회 생성하고, BE3는 이를 `JOB-CRAWL-INGEST`의 입력으로 사용한다.

필수 기능:

- 모든 공고에 교육용 가상 데이터임을 표시
- `job_id`와 `content_hash` 기반 중복 방지
- 신규·변경·마감 공고의 증분 처리
- 직무·경력·지역·고용형태·모집 상태 필터
- 공고 원문 링크, 추천 근거, 유사도 반환
- 기업 유사도와 공고 유사도는 별도 검색
- 스케줄 실행과 수동 재실행 지원

## 6. 독립 실행과 Mock 계약

각 담당자는 다른 담당자의 워크플로우 없이 자신의 영역을 실행할 수 있어야 한다.

| 담당 | 독립 실행 조건 | Mock |
|---|---|---|
| BE1 | LLM + Tavily 또는 Tavily Mock만 연결 | BE2/BE3 응답 Mock |
| BE2 | 기업·재무 API 또는 저장된 샘플 JSON | 기업·재무 샘플 데이터 |
| BE3 | 샘플 HTML과 로컬/샘플 임베딩 | DB 저장·검색 Mock |

Mock은 실제 모듈과 동일한 공통 JSON 입출력을 반환해야 하며, 통합 시 Endpoint 또는 Sub-workflow 교체만으로 전환할 수 있어야 한다.

## 7. 공통 JSON 인터페이스

### 8.1 입력

```json
{
  "trace_id": "uuid",
  "request_id": "uuid",
  "source": "chat|schedule|manual",
  "requested_at": "ISO-8601",
  "payload": {
    "query": "사용자 질의",
    "company_name": null,
    "company_id": null,
    "filters": {}
  },
  "options": {
    "dry_run": false,
    "top_k": 5
  }
}
```

### 8.2 성공 출력

```json
{
  "ok": true,
  "trace_id": "uuid",
  "workflow_id": "BE2-AGENT",
  "data": {},
  "warnings": [],
  "evidence": [
    {"title": "출처 제목", "url": "https://...", "published_at": null}
  ],
  "error": null,
  "metrics": {"duration_ms": 0}
}
```

### 8.3 실패 출력

```json
{
  "ok": false,
  "trace_id": "uuid",
  "workflow_id": "BE3-AGENT",
  "data": null,
  "warnings": [],
  "evidence": [],
  "error": {
    "code": "NO_RESULT",
    "message": "검색 결과가 없습니다.",
    "retryable": false
  },
  "metrics": {"duration_ms": 0}
}
```

### 8.4 공통 오류 코드

`NO_RESULT`, `VALIDATION_ERROR`, `UPSTREAM_AUTH_ERROR`, `UPSTREAM_TIMEOUT`, `UPSTREAM_RATE_LIMIT`, `DB_CONSTRAINT_ERROR`, `EMBEDDING_DIMENSION_ERROR`, `MODULE_UNAVAILABLE`, `PARTIAL_FAILURE`

## 8. 필수 기능(P0)

- Hosted Chat에서 자연어 질의 수신·응답
- BE1 단독 Tavily 기업·뉴스 검색
- 세션 대화 기억과 후속 질문 처리
- BE1의 BE2·BE3 선택 호출과 결과 통합
- BE2의 기업 기본정보·재무정보 조회 및 분석
- 기업 식별자 기준 중복 방지
- BE2의 DB 구조·운영 결정 및 관리
- BE2가 1회 생성한 가상 공고의 HTML 수집
- 공고 정규화·청킹·임베딩·pgvector 적재
- Metadata 조건과 자연어 기반 공고 검색
- 신규·변경·마감 공고 처리
- 추천 근거·원문 링크·출처·기준일 반환
- API 오류·검색 결과 없음·모듈 미연동 처리
- 예약 실행과 수동 재실행
- 담당자별 독립 실행 및 Mock 실행

## 9. 미확정 사항

개발 시작 전에 아래 값을 확정하고, 확정 전에는 환경변수 또는 Mock을 사용한다.

- LLM 제공자, 모델명, temperature, context 제한
- 임베딩 제공자·모델명·벡터 차원
- Tavily API 키와 검색 한도
- 기업·재무 API의 정확한 제공기관, endpoint, 인증 방식, 호출 한도
- Supabase 프로젝트 URL·키·RLS 정책
- n8n 호스팅 방식, timezone, 스케줄 실행 시간
- 채용공고 HTML 저장 위치와 접근 URL 규칙
- 실제 운영 데이터 사용 여부 및 개인정보 처리 범위

## 10. 최종 검수 기준

- [ ] BE1이 BE2·BE3 없이 실행되고 기업·뉴스 검색 결과를 반환한다.
- [ ] BE2가 독립 실행되어 기업·재무 정보와 기준일·출처를 반환한다.
- [ ] BE3가 독립 실행되어 샘플 HTML을 검색 가능한 벡터 데이터로 만든다.
- [ ] BE1에서 BE2·BE3를 각각 호출하고 복합 질의를 통합한다.
- [ ] 모든 Sub-workflow가 공통 JSON 계약을 준수한다.
- [ ] Mock을 실제 모듈로 교체해도 호출 계약이 바뀌지 않는다.
- [ ] 동일 기업·공고 재처리 시 중복 데이터가 생성되지 않는다.
- [ ] 마감 공고와 잘못된 벡터 차원이 검색·적재에서 제외된다.
- [ ] API 오류, timeout, 결과 없음, 모듈 미연동이 오류 코드와 함께 반환된다.
- [ ] 예약 실행과 수동 재실행이 모두 가능하다.
- [ ] 워크플로우 JSON, 환경변수 목록, 테스트 결과를 제출한다.
