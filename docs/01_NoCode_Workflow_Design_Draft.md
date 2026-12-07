# 산출물 1. 노코드 워크플로우 설계서

## 문서 관리

| 항목 | 내용 |
|---|---|
| 프로젝트 | ConnectJob |
| 산출물 번호 | 1번 |
| 문서 버전 | v0.3 |
| 문서 상태 | 설계서 / 스켈레톤 반영본 |
| 작성 기준일 | 2026-12-04 |
| 기준 요구사항 | `docs/ConnectJob_PRD.md` |
| 구현 기준 | `workflows/*.json` |
| 작성 목적 | n8n 노드 구성, 연결 관계, 입출력 계약, 오류 처리 및 구현 범위 정의 |

> 본 문서는 완성된 운영 시스템의 결과서가 아니라, 현재 저장소에 작성된 n8n 스켈레톤을 기준으로 정리한 구현 설계 산출물이다. 실제 API, DB, Credential, LLM 및 벡터 검색 연결 전후의 차이를 구분하여 기록한다.

## 1. 프로젝트 개요

ConnectJob은 사용자의 자연어 질의를 n8n Hosted Chat으로 받아 기업 정보, 재무 분석, 채용공고 검색·추천을 수행하는 워크플로우 기반 서비스다.

### 1.1 설계 목표

- 질의 오케스트레이터가 사용자 질의를 받고 의도를 분류한다.
- 필요한 기능을 Tavily, 기업·재무 분석 에이전트, 채용공고 RAG 에이전트 Sub-workflow로 라우팅한다.
- 각 모듈의 결과를 하나의 공통 응답 구조로 통합한다.
- 모듈이 아직 구현되지 않은 경우에도 오류 원인과 제한사항을 명확히 반환한다.
- 노코드 화면에서 처음 보는 팀원도 노드명과 Sticky Note만으로 흐름을 이해할 수 있게 한다.

### 1.2 담당 역할

| 역할 | 담당자 | 워크플로우 관련 책임 |
|---|---|---|
| PM | 최경락 | 공통 계약, 전체 통합, 실행 환경, 최종 검수 |
| 질의 오케스트레이터 | 백승주 | Main Agent, Hosted Chat, Tavily, 결과 통합 |
| 기업·재무 분석 | 박동준 | 기업·재무 조회, 유사 기업 분석, 기업 DB, 교육용 공고 1회 생성 |
| 채용공고 RAG | 노지훈 | 전달받은 공고의 수집·정규화, 임베딩, 벡터 검색, 추천 |

## 2. 현재 구현 범위 및 상태

| 구분 | 현재 파일 | 현재 상태 | 실제 구현 여부 |
|---|---|---|---|
| 질의 오케스트레이터 Main | `workflows/main/be1-main-orchestrator.json` | Chat 입력부터 응답까지의 메인 흐름 | LLM Credential과 Tool Workflow ID 설정 필요 |
| 기업·재무 분석 | `workflows/agents/be2-company-analysis-agent.json` | 기업정보·재무·유사기업 분기 | API·DB 로직은 Placeholder |
| 채용공고 RAG | `workflows/agents/be3-job-rag-agent.json` | 검색·수집·정규화·임베딩 분기 | 실제 RAG 로직은 Placeholder |
| Tavily | 질의 오케스트레이터의 `웹 검색 도구 (Tavily 연결 자리)` | Workflow Tool 연결 자리 | HTTP Request 기반 Sub-workflow 추가 필요 |

현재 JSON은 n8n으로 Import할 수 있는 구조와 연결 뼈대를 제공하지만, 모든 외부 Credential과 실제 업무 로직이 연결된 실행 완성본은 아니다.

## 3. 전체 시스템 구조

```mermaid
flowchart LR
    U[Hosted Chat\n사용자 질문] --> B1[질의 오케스트레이터\n메인 코어 워크플로우]
    B1 --> N[입력 정규화]
    N --> A[AI Agent\n의도 분류·도구 선택]
    A -. AI Tool .-> T[Tavily 검색 Sub-workflow]
    A -. AI Tool .-> B2[기업·재무 분석 에이전트\nSub-workflow]
    A -. AI Tool .-> B3[채용공고 RAG 에이전트\nSub-workflow]
    T --> M[결과 통합]
    B2 --> M
    B3 --> M
    A --> M
    M --> R[최종 응답]
    B2 --> DB1[(기업·재무 DB)]
    B3 --> DB2[(pgvector DB)]
```

### 3.1 호출 관계

- 질의 오케스트레이터는 사용자와 직접 연결되는 Main Workflow다.
- 기업·재무 분석 에이전트와 채용공고 RAG 에이전트는 `Execute Workflow Trigger`로 시작하는 Sub-workflow다.
- 질의 오케스트레이터의 `Workflow Tool`이 두 전문 에이전트를 AI Agent 도구로 호출한다.
- Tavily도 같은 방식으로 별도 Sub-workflow로 구성하는 것을 기준으로 한다.
- 현재 질의 오케스트레이터 JSON의 Tool Workflow ID는 `REPLACE_TAVILY_WORKFLOW_ID`, `REPLACE_BE2_WORKFLOW_ID`, `REPLACE_BE3_WORKFLOW_ID`로 남아 있다.

## 4. 공통 입출력 계약

### 4.1 표준 입력

```json
{
  "trace_id": "trace-uuid",
  "request_id": "request-uuid",
  "source": "chat|schedule|manual",
  "requested_at": "2026-12-04T09:00:00.000Z",
  "session_id": "chat-session-id",
  "payload": {
    "query": "사용자 질의",
    "company_name": null,
    "company_id": null,
    "operation": null,
    "filters": {}
  },
  "options": {
    "dry_run": true,
    "top_k": 5
  }
}
```

| 필드 | 필수 여부 | 설명 |
|---|---:|---|
| `trace_id` | 권장 | 한 요청의 전체 흐름 추적용 ID |
| `request_id` | 권장 | 개별 실행 식별용 ID |
| `source` | 권장 | `chat`, `schedule`, `manual` 중 실행 출처 |
| `payload.query` | 필수 | 사용자의 자연어 질의 |
| `payload.operation` | 선택 | 기업·재무 분석 에이전트와 채용공고 RAG 에이전트가 분기할 작업 유형 |
| `payload.filters` | 선택 | 직무·지역·경력·고용형태 등 검색 필터 |
| `options.top_k` | 선택 | 검색 결과 개수 기본값 5 |
| `options.dry_run` | 선택 | 스켈레톤 및 테스트 실행 여부 |

질의 오케스트레이터의 `입력 정규화` 노드는 Chat Trigger의 `chatInput` 또는 일반 입력의 `query`를 읽어 표준 계약을 생성한다. 현재 기본값은 `source=chat`, `dry_run=true`, `top_k=5`다.

### 4.2 작업 유형

| 모듈 | `operation` 값 | 의미 |
|---|---|---|
| 기업·재무 분석 에이전트 | `company_lookup` | 기업 기본정보 조회 |
| 기업·재무 분석 에이전트 | `financial_analysis` | 재무정보 조회·분석 |
| 기업·재무 분석 에이전트 | `similar_companies` | 유사 기업 검색 |
| 채용공고 RAG 에이전트 | `search` | 채용공고 검색·추천 |
| 채용공고 RAG 에이전트 | `ingest` | HTML 수집·정규화·임베딩·적재 |

현재 전문 에이전트들은 `operation`이 없으면 질의에 포함된 한글 키워드로 임시 판별한다. 실제 구현에서는 질의 오케스트레이터 Agent 또는 명시적인 입력 필드로 작업 유형을 전달한다.

### 4.3 표준 출력

```json
{
  "ok": true,
  "trace_id": "trace-uuid",
  "workflow_id": "BE1-MAIN",
  "data": {},
  "warnings": [],
  "evidence": [],
  "error": null,
  "metrics": {
    "duration_ms": 0
  }
}
```

실패 또는 미구현 모듈의 예시는 다음과 같다.

```json
{
  "ok": false,
  "trace_id": "trace-uuid",
  "workflow_id": "BE3-AGENT",
  "data": null,
  "warnings": [
    "채용공고 RAG 에이전트는 현재 스켈레톤 상태입니다. 실제 수집·정규화·임베딩·검색 로직을 연결해야 합니다."
  ],
  "evidence": [],
  "error": {
    "code": "MODULE_UNAVAILABLE",
    "message": "채용공고 RAG 에이전트 실제 구현이 아직 연결되지 않았습니다.",
    "retryable": false
  },
  "metrics": {
    "duration_ms": 0
  }
}
```

### 4.4 공통 오류 코드

| 코드 | 의미 |
|---|---|
| `VALIDATION_ERROR` | 필수 입력값 누락 또는 형식 오류 |
| `NO_RESULT` | 검색 결과 없음 |
| `UPSTREAM_AUTH_ERROR` | 외부 API 인증 실패 |
| `UPSTREAM_TIMEOUT` | 외부 API 응답 시간 초과 |
| `UPSTREAM_RATE_LIMIT` | 외부 API 호출 한도 초과 |
| `DB_CONSTRAINT_ERROR` | DB 제약조건 위반 |
| `EMBEDDING_DIMENSION_ERROR` | 임베딩 차원 불일치 |
| `MODULE_UNAVAILABLE` | Sub-workflow 또는 모듈 미연동 |
| `PARTIAL_FAILURE` | 복합 요청에서 일부 모듈만 실패 |

## 5. 질의 오케스트레이터 Main Workflow 설계

### 5.1 메인 실행 흐름

```mermaid
flowchart LR
    T[채팅 입력 받기\nChat Trigger] --> N[입력 정규화\nCode]
    N --> A[질의 오케스트레이터\nAI Agent]
    A --> I[결과 통합 및\n공통 응답 만들기]
    I --> R[채팅으로 최종 응답 보내기\nRespond to Webhook]
    CM[채팅 모델] -.-> A
    MM[대화 기억] -.-> A
    WT[웹 검색 도구\nTavily 연결 자리] -.-> A
    C2[기업 분석 도구\n기업·재무 분석 에이전트 연결 자리] -.-> A
    C3[채용공고 검색 도구\n채용공고 RAG 에이전트 연결 자리] -.-> A
```

### 5.2 노드 명세

| 순서 | 실제 노드명 | n8n 노드 유형 | 역할 | 상태 |
|---:|---|---|---|---|
| 1 | `채팅 입력 받기` | Chat Trigger | Hosted Chat 입력 수신 | 스켈레톤 구성 |
| 2 | `입력 정규화` | Code | ID·시간·질의·기본 옵션 생성 | 기본 코드 구성 |
| 3 | `질의 오케스트레이터 (의도 분류·도구 선택)` | AI Agent | 질의 의도 분석 및 Tool 선택 | Chat Model 필요 |
| 4 | `채팅 모델 (Credential 설정 필요)` | OpenAI Chat Model | Agent의 언어 모델 | Credential 필요 |
| 5 | `대화 기억 (Simple Memory)` | Simple Memory | 세션별 대화 기억 | 세션 매핑 확인 필요 |
| 6 | `웹 검색 도구 (Tavily 연결 자리)` | Workflow Tool | Tavily Sub-workflow 호출 | Workflow ID 교체 필요 |
| 7 | `기업 분석 도구 (기업·재무 분석 에이전트 연결 자리)` | Workflow Tool | 기업·재무 분석 Sub-workflow 호출 | Workflow ID 교체 필요 |
| 8 | `채용공고 검색 도구 (채용공고 RAG 에이전트 연결 자리)` | Workflow Tool | 채용공고 RAG Sub-workflow 호출 | Workflow ID 교체 필요 |
| 9 | `결과 통합 및 공통 응답 만들기` | Code | Agent 출력과 표준 메타데이터 결합 | 기본 코드 구성 |
| 10 | `채팅으로 최종 응답 보내기` | Respond to Webhook | Chat 화면에 최종 응답 반환 | 연결 구성 |

AI Agent에 연결되는 Chat Model, Memory, Workflow Tool은 일반 Main 연결과 별도의 AI 연결로 관리한다. JSON의 Tool Workflow ID는 실제 n8n에서 각 Sub-workflow를 저장한 뒤 교체해야 한다.

### 5.3 질의 오케스트레이터 라우팅 기준

| 사용자 요청 | 우선 호출 대상 | 결과 처리 |
|---|---|---|
| 기본 기업정보·최근 뉴스 | Tavily | 검색 결과와 출처를 응답 |
| 공식 기업정보·재무 분석 | 기업·재무 분석 에이전트 | 기업 데이터와 기준일을 포함 |
| 유사 기업·기업 비교 | 기업·재무 분석 에이전트 | 비교 기준과 결과를 포함 |
| 채용공고 검색·추천 | 채용공고 RAG 에이전트 | 필터, 유사도, 추천 근거를 포함 |
| 기업 + 채용공고 복합 분석 | 기업·재무 분석 에이전트 + 채용공고 RAG 에이전트 | 성공 모듈 결과와 부분 실패 경고를 함께 반환 |

## 6. Tavily 검색 Sub-workflow 설계

현재 n8n 환경에는 Tavily 전용 노드가 없으므로 `HTTP Request` 노드로 구성한다. n8n의 HTTP Request 노드는 REST API 호출 및 AI Agent Tool 연결에 사용할 수 있다. [n8n HTTP Request 문서](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)

### 6.1 권장 흐름

```mermaid
flowchart LR
    T[Sub-workflow 입력 받기\nExecute Workflow Trigger] --> N[검색 입력 정규화]
    N --> H[Tavily 웹 검색 요청\nHTTP Request]
    H --> R[Tavily 결과 공통 형식 변환]
    R --> O[검색 결과 반환]
```

### 6.2 HTTP Request 설정

| 항목 | 값 |
|---|---|
| Method | `POST` |
| URL | `https://api.tavily.com/search` |
| 인증 | Header Auth Credential |
| Header | `Authorization: Bearer tvly-...` |
| Content-Type | `application/json` |
| Body | `query`, `topic`, `search_depth`, `max_results` |

예시 Body:

```json
{
  "query": "={{ $json.payload.query || $json.query }}",
  "topic": "news",
  "search_depth": "basic",
  "max_results": 5,
  "language": "ko",
  "include_answer": false,
  "include_raw_content": false
}
```

Tavily 공식 검색 API는 `POST https://api.tavily.com/search`와 Bearer 인증을 사용한다. 응답에는 `results` 배열의 제목, URL, 내용, 점수, 게시일 등을 포함할 수 있다. [Tavily Search API 문서](https://docs.tavily.com/documentation/api-reference/endpoint/search)

API Key는 n8n Credential에 저장하고 Workflow JSON, `.env.example`, Git 저장소에는 기록하지 않는다.

## 7. 기업·재무 분석 에이전트 Sub-workflow 설계

### 7.1 실행 흐름

```mermaid
flowchart LR
    T[Sub-workflow 입력 받기] --> N[입력 정규화 및\n요청 유형 확인]
    N --> C{기업 기본정보\n요청인가?}
    C -->|예| CL[기업 기본정보\n조회 로직 자리]
    C -->|아니오| F{재무 분석\n요청인가?}
    F -->|예| FL[재무정보 조회·계산\n로직 자리]
    F -->|아니오| S{유사 기업\n요청인가?}
    S -->|예| SL[유사 기업 검색\n로직 자리]
    S -->|아니오| R[기업·재무 분석 공통 응답 만들기]
    CL --> R
    FL --> R
    SL --> R
```

### 7.2 노드 및 구현 책임

| 실제 노드명 | 역할 | 구현 예정 내용 |
|---|---|---|
| `Sub-workflow 입력 받기` | 질의 오케스트레이터 입력 수신 | Execute Workflow Trigger |
| `입력 정규화 및 요청 유형 확인` | 작업 유형 결정 | `company_lookup`, `financial_analysis`, `similar_companies` |
| `기업 기본정보 요청인가?` | 첫 번째 분기 | 기업 식별자 기준 분기 |
| `기업 기본정보 조회 로직 자리` | 기업 정보 처리 | 기업 API 조회·정규화·DB 조회 |
| `재무 분석 요청인가?` | 두 번째 분기 | 재무 분석 요청 여부 확인 |
| `재무정보 조회·계산 로직 자리` | 재무 처리 | 재무 API 조회, 파생 지표 계산 |
| `유사 기업 요청인가?` | 세 번째 분기 | 유사 기업 요청 여부 확인 |
| `유사 기업 검색 로직 자리` | 유사 기업 처리 | 비교 기준 설정 및 검색 |
| `기업·재무 분석 공통 응답 만들기` | 결과 표준화 | 미구현 시 `MODULE_UNAVAILABLE` 반환 |

### 7.3 기업·재무 분석 데이터 원칙

- 기업 식별자는 기업명만 사용하지 않고 고유 식별자를 함께 관리한다.
- 재무 금액의 단위와 기준일을 결과에 포함한다.
- 매출액, 영업이익 등 파생 지표 계산은 Code 또는 SQL에서 수행한다.
- LLM은 계산값을 만들지 않고 결과 해석과 설명에 사용한다.
- 실제 기업·재무 API Credential 및 DB 연결은 기업·재무 분석 담당 범위다.

## 8. 채용공고 RAG 에이전트 Sub-workflow 설계

### 8.1 실행 흐름

```mermaid
flowchart LR
    T[Sub-workflow 입력 받기] --> N[입력 정규화 및\n작업 유형 확인]
    N --> S{채용공고 검색\n요청인가?}
    S -->|예| SL[채용공고 검색\n로직 자리]
    S -->|아니오| I{수집·적재\n요청인가?}
    I -->|예| H[HTML 수집·정규화\n로직 자리]
    H --> E[청킹·임베딩·벡터\n적재 로직 자리]
    I -->|아니오| R[채용공고 RAG 공통 응답 만들기]
    SL --> R
    E --> R
```

### 8.2 노드 및 구현 책임

| 실제 노드명 | 역할 | 구현 예정 내용 |
|---|---|---|
| `Sub-workflow 입력 받기` | 질의 오케스트레이터 입력 수신 | Execute Workflow Trigger |
| `입력 정규화 및 작업 유형 확인` | 작업 유형 결정 | `search`, `ingest` |
| `채용공고 검색 요청인가?` | 검색 분기 | 자연어 공고 검색 여부 확인 |
| `채용공고 검색 로직 자리` | 공고 검색 | Metadata 필터 + Vector Search |
| `수집·적재 요청인가?` | 적재 분기 | 수집·임베딩 요청 여부 확인 |
| `HTML 수집·정규화 로직 자리` | 원문 정리 | HTML 수집, 본문 추출, 정규화 |
| `청킹·임베딩·벡터 적재 로직 자리` | RAG 적재 | 청킹, 임베딩 생성, pgvector 저장 |
| `채용공고 RAG 공통 응답 만들기` | 결과 표준화 | 미구현 시 `MODULE_UNAVAILABLE` 반환 |

### 8.3 채용공고 RAG 데이터 원칙

- 기업·재무 분석 에이전트가 1회 생성한 교육용 공고 JSON·HTML 또는 외부 HTML을 입력으로 받는다.
- 모든 공고에는 교육용 가상 데이터 여부를 표시한다.
- 공고 식별자는 `job_id`와 `content_hash`를 함께 사용한다.
- 검색 조건은 직무, 경력, 지역, 고용형태, 모집 상태를 지원한다.
- 검색 결과에는 원문 링크, 추천 근거, 유사도 점수를 포함한다.
- 임베딩 차원과 pgvector 컬럼 차원을 일치시킨다.
- 수집·적재는 신규, 변경, 마감 상태를 구분하여 증분 처리한다.

## 9. 오류 및 부분 실패 처리

| 상황 | 처리 방식 | 응답 코드 |
|---|---|---|
| 질의가 비어 있음 | 입력 정규화 단계에서 중단 | `VALIDATION_ERROR` |
| 외부 API 인증 실패 | 해당 모듈 실패와 원인 기록 | `UPSTREAM_AUTH_ERROR` |
| 외부 API 시간 초과 | 재시도 여부를 기록하고 경고 반환 | `UPSTREAM_TIMEOUT` |
| Tavily 호출 한도 초과 | 결과 없이 제한사항 반환 | `UPSTREAM_RATE_LIMIT` |
| 검색 결과 없음 | 빈 목록과 검색 조건 반환 | `NO_RESULT` |
| 전문 에이전트가 Placeholder | 다른 모듈은 유지하고 경고 반환 | `MODULE_UNAVAILABLE` |
| 복합 요청 중 일부 실패 | 성공한 결과를 유지하고 경고 추가 | `PARTIAL_FAILURE` |
| DB 제약조건 위반 | 저장 실패와 대상 식별자 기록 | `DB_CONSTRAINT_ERROR` |
| 임베딩 차원 불일치 | 적재 중단 및 모델/컬럼 확인 | `EMBEDDING_DIMENSION_ERROR` |

현재 전문 에이전트의 공통 응답 노드는 Placeholder가 남아 있는 경우 `ok=false`, `error.code=MODULE_UNAVAILABLE`을 반환하도록 구현되어 있다. 질의 오케스트레이터의 결과 통합 노드는 현재 Agent 출력 중심의 기본 래퍼이며, 실제 구현 단계에서 모듈별 오류를 읽어 `PARTIAL_FAILURE`까지 확장한다.

## 10. Credential 및 보안 관리

- Tavily API Key는 n8n Credential의 Header Auth로 저장한다.
- Chat Model API Key도 n8n Credential으로 관리한다.
- DB 비밀번호와 `N8N_ENCRYPTION_KEY`는 `.env`에만 두고 Git에 올리지 않는다.
- Workflow JSON에는 API Key, OAuth Secret, DB Password를 기록하지 않는다.
- `N8N_ENCRYPTION_KEY`는 n8n 데이터 볼륨을 만든 뒤 변경하지 않는다.
- 운영 환경에서는 실습용 단순 비밀번호를 사용하지 않는다.

## 11. Import 및 연결 절차

1. n8n을 `http://localhost:5678`에서 연다.
2. `agents/be2-company-analysis-agent.json`, `agents/be3-job-rag-agent.json`을 먼저 Import한다.
3. 각 Sub-workflow를 저장하고 실제 Workflow ID를 확인한다.
4. Tavily Sub-workflow를 만들고 HTTP Request Credential과 API Key를 설정한다.
5. `main/be1-main-orchestrator.json`을 Import한다.
6. Chat Model Credential을 `채팅 모델 (Credential 설정 필요)`에 연결한다.
7. 질의 오케스트레이터의 세 Workflow Tool에서 Placeholder Workflow ID를 실제 ID로 교체한다.
8. Hosted Chat에서 기본 질의, 기업 질의, 재무 질의, 채용공고 질의를 순서대로 테스트한다.

## 12. 검증 결과

| 검증 항목 | 결과 |
|---|---|
| 질의 오케스트레이터 JSON 파싱 | 통과 |
| 기업·재무 분석 JSON 파싱 | 통과 |
| 채용공고 RAG JSON 파싱 | 통과 |
| 노드 연결 대상 누락 | 없음 |
| 한글 노드명 | 세 워크플로우에 기능 중심 명칭 반영 |
| Sticky Note | 질의 오케스트레이터 6개, 기업·재무 분석 6개, 채용공고 RAG 7개 |
| n8n 로컬 상태 | `http://localhost:5678/healthz` 응답 200 확인 |
| 실제 Tavily 검색 실행 | API Credential 연결 전 |
| 실제 기업·재무 분석 조회 | 미구현 |
| 실제 채용공고 RAG 검색·적재 | 미구현 |

## 13. 구현 및 검수 체크리스트

### 13.1 질의 오케스트레이터

- [ ] Chat Model Credential 연결
- [ ] Simple Memory 세션 키 확인
- [ ] Tavily Sub-workflow ID 연결
- [ ] 기업·재무 분석 Sub-workflow ID 연결
- [ ] 채용공고 RAG Sub-workflow ID 연결
- [ ] 결과 통합 시 `warnings`, `evidence`, `error` 매핑

### 13.2 기업·재무 분석

- [ ] 기업 기본정보 API 또는 DB 조회 구현
- [ ] 재무 데이터 조회·정규화 구현
- [ ] 파생 지표 계산 구현
- [ ] 유사 기업 기준 및 검색 구현
- [ ] 출처와 기준일 응답 구현

### 13.3 채용공고 RAG

- [ ] 기업·재무 분석 에이전트의 1회 생성 공고 JSON·HTML 입력 계약 확인
- [ ] HTML 수집·정규화 구현
- [ ] 청킹 기준 확정
- [ ] 임베딩 모델과 차원 확정
- [ ] pgvector 적재 구현
- [ ] metadata 필터 + Vector Search 구현
- [ ] 원문 링크·유사도·추천 근거 반환

## 14. 미결정 사항

- LLM 제공자, 모델명, temperature
- Tavily 검색 한도와 `basic`/`advanced` 사용 기준
- Chat session ID와 Simple Memory 키 매핑
- 기업·재무 분석·채용공고 RAG 실제 Workflow ID
- 기업·재무 API 종류와 호출 주기
- 임베딩 모델과 pgvector 차원
- 스케줄 실행 시각과 timezone
- 최종 답변의 출처 표시 형식

## 부록 A. 관련 파일

- 요구사항: `docs/ConnectJob_PRD.md`
- 질의 오케스트레이터: `workflows/main/be1-main-orchestrator.json`
- 기업·재무 분석 에이전트: `workflows/agents/be2-company-analysis-agent.json`
- 채용공고 RAG 에이전트: `workflows/agents/be3-job-rag-agent.json`
- 워크플로우 관리 규칙: `workflows/README.md`

## TODO: 추가 반영 항목

### TODO-01. 실제 Credential 및 Workflow ID 연결 결과

### TODO-02. 질의 오케스트레이터 실제 실행 화면

### TODO-03. 기업·재무 분석 에이전트 실제 API·DB 연동 결과

### TODO-04. 채용공고 RAG 에이전트 실제 HTML·DB·임베딩 연동 결과

### TODO-05. 통합 테스트 및 오류 처리 결과

### TODO-06. 최종 노드 구성과 운영 설정
