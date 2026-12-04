# 노코드 워크플로우 설계서 (초안)

| 항목 | 내용 |
|---|---|
| 프로젝트 | ConnectJob |
| 문서 상태 | 초안 / 구현 전 |
| 기준 문서 | `docs/ConnectJob_PRD.md` |
| 작성 목적 | n8n에서 구현할 워크플로우의 노드, 연결, 입출력, 예외 흐름 정의 |
| 현재 스켈레톤 | `workflows/be1-main-skeleton.json`, `workflows/be2-company-agent-skeleton.json`, `workflows/be3-job-rag-skeleton.json` |

> 현재 저장소의 JSON은 실행 가능한 완성본이 아니라, 한글 노드명·연결·입출력 계약·구현 위치를 보여주는 스켈레톤입니다. 아래 내용은 PRD와 현재 스켈레톤을 바탕으로 작성한 구현 전 설계 초안입니다.

## 1. 설계 목표

사용자의 자연어 질의를 n8n Hosted Chat으로 받아 의도를 분류하고, 필요한 모듈을 호출한 뒤, 출처와 경고를 포함한 하나의 응답으로 통합한다.

핵심 원칙은 다음과 같다.

- BE1은 BE2·BE3가 없어도 Tavily 기반 기본 검색으로 실행된다.
- BE2와 BE3는 n8n Sub-workflow로 분리한다.
- Mock과 실제 Sub-workflow는 같은 JSON 계약을 사용한다.
- 계산은 Code/SQL에서 수행하고, LLM은 해석과 설명에 사용한다.
- 부분 실패는 전체 실패로 처리하지 않고 `warnings`와 오류 코드로 전달한다.

## 2. 목표 시스템 흐름

```mermaid
flowchart LR
    U[Hosted Chat] --> N[입력 정규화]
    N --> A[BE1 Core Agent]
    A --> T[Tavily Search]
    A --> C[BE2 Company Agent Tool]
    A --> J[BE3 Job RAG Tool]
    C --> CI[기업·재무 결과]
    J --> JI[채용공고 결과]
    T --> M[결과 통합]
    CI --> M
    JI --> M
    M --> R[Respond to Chat]
```

## 3. 공통 인터페이스

### 3.1 입력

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

### 3.2 성공 출력

```json
{
  "ok": true,
  "trace_id": "uuid",
  "workflow_id": "BE1-MAIN",
  "data": {},
  "warnings": [],
  "evidence": [],
  "error": null,
  "metrics": {"duration_ms": 0}
}
```

### 3.3 실패 출력

```json
{
  "ok": false,
  "trace_id": "uuid",
  "workflow_id": "BE3-AGENT",
  "data": null,
  "warnings": [],
  "evidence": [],
  "error": {
    "code": "MODULE_UNAVAILABLE",
    "message": "채용공고 모듈을 사용할 수 없습니다.",
    "retryable": false
  },
  "metrics": {"duration_ms": 0}
}
```

공통 오류 코드는 `NO_RESULT`, `VALIDATION_ERROR`, `UPSTREAM_AUTH_ERROR`, `UPSTREAM_TIMEOUT`, `UPSTREAM_RATE_LIMIT`, `DB_CONSTRAINT_ERROR`, `EMBEDDING_DIMENSION_ERROR`, `MODULE_UNAVAILABLE`, `PARTIAL_FAILURE`를 사용한다.

## 4. BE1 Main Workflow 설계

| 순서 | n8n 노드 | 역할 | 주요 설정 초안 |
|---:|---|---|---|
| 1 | `Chat Trigger` | Hosted Chat 질의 수신 | 세션 ID와 사용자 질의 확보 |
| 2 | `Set` 또는 `Code` | 입력 정규화 | `trace_id`, `request_id`, `requested_at`, `source` 생성 |
| 3 | `AI Agent` | 의도 분류와 도구 선택 | 기업/재무/공고/복합 질의 라우팅 |
| 4 | `Chat Model` | Agent용 LLM | 모델명·temperature는 미확정 |
| 5 | `Simple Memory` | 세션 대화 기억 | Chat session ID와 연결 |
| 6 | `Tavily Search` | 기본 기업·뉴스 검색 | BE2 미연동 시 기본 검색 경로로 사용 |
| 7 | `Company Agent Tool` | BE2 호출 | Mock Sub-workflow로 먼저 연결 |
| 8 | `Job RAG Tool` | BE3 호출 | Mock Sub-workflow로 먼저 연결 |
| 9 | `Code` 또는 `Set` | 결과 통합 | `data`, `warnings`, `evidence`, `error` 정리 |
| 10 | `Respond to Chat` | 최종 응답 | 사용자에게 자연어 응답 반환 |

### 4.1 라우팅 기준

| 사용자 요청 유형 | 기본 호출 대상 | 실패 시 동작 |
|---|---|---|
| 기본 기업정보·최근 뉴스 | Tavily | 검색 결과와 출처 반환 |
| 공식 기업정보·재무 분석 | BE2 | Tavily 결과와 한계 안내 |
| 유사 기업·기업 비교 | BE2 | 비교 불가 사유와 대체 정보 안내 |
| 채용공고 검색·추천 | BE3 | 공고 기능 제한 안내 |
| 기업 + 채용공고 복합 분석 | BE2 + BE3 | 성공한 모듈 결과만 통합하고 부분 실패 표시 |

## 5. Sub-workflow 설계

### 5.1 BE2 Company Research

| Workflow ID | 역할 | 초안 입력 | 초안 출력 |
|---|---|---|---|
| `BE2-AGENT` | 기업 조회·분석·유사 기업 검색 | 공통 입력 | 기업 분석, 출처, 기준일 |
| `COMPANY-COLLECT` | 기업 기본정보 수집·정규화·저장 | 기업 식별자 | 저장 결과와 중복 여부 |
| `FINANCIAL-COLLECT` | 재무정보 수집·정규화·저장 | 기업 식별자, 기준 기간 | 재무 지표와 기준일 |

BE2가 관리하는 DB 구조, 테이블, 인덱스, 권한, Migration은 BE2 확정 사항으로 남겨둔다.

### 5.2 BE3 Job RAG

| Workflow ID | 역할 | 초안 입력 | 초안 출력 |
|---|---|---|---|
| `BE3-AGENT` | 자연어 공고 검색·추천 | 질의와 필터 | 공고 목록, 유사도, 추천 근거 |
| `JOB-GENERATE` | 교육용 가상 공고 JSON·HTML 생성 | 생성 조건 | 공고 JSON·HTML |
| `JOB-CRAWL-INGEST` | HTML 정규화·청킹·임베딩·적재 | HTML 또는 URL | 적재 건수와 오류 |
| `JOB-SEARCH` | Metadata 필터 + Vector Search | 질의, 필터, `top_k` | 공고 목록과 원문 링크 |

## 6. Mock 교체 전략

1. BE1은 BE2·BE3 대신 Mock Sub-workflow를 호출한다.
2. Mock은 실제 모듈과 동일한 공통 JSON을 반환한다.
3. 각 BE가 완료되면 Tool의 대상 workflow만 실제 Sub-workflow로 교체한다.
4. BE1의 입력·출력 매핑은 변경하지 않는다.

## 7. 오류 및 부분 실패 처리

- 입력 필수값이 없으면 `VALIDATION_ERROR`를 반환한다.
- 검색 결과가 없으면 `NO_RESULT`와 빈 `evidence`를 반환한다.
- 외부 API timeout/rate limit은 각각 `UPSTREAM_TIMEOUT`/`UPSTREAM_RATE_LIMIT`으로 기록한다.
- BE2 또는 BE3가 미연동이면 `MODULE_UNAVAILABLE`과 기능 제한을 `warnings`에 넣는다.
- 복합 질의에서 한 모듈만 실패하면 성공한 모듈 결과를 유지하고 `PARTIAL_FAILURE`로 표시한다.
- 모든 오류에는 `trace_id`, `workflow_id`, `metrics.duration_ms`를 남긴다.

## 8. 구현 순서 초안

- [ ] 공통 JSON 계약 Code node 작성
- [ ] BE2·BE3 Mock Sub-workflow 작성
- [ ] BE1 Main Workflow에서 Mock 호출
- [ ] Tavily 기본 검색과 Simple Memory 연결
- [ ] 결과 통합 및 오류 처리 검증
- [ ] BE2 실제 Sub-workflow로 교체
- [ ] BE3 실제 Sub-workflow로 교체
- [ ] 복합 질의와 부분 실패 통합 테스트

## 9. 확정이 필요한 값

- LLM 제공자·모델명·temperature
- Tavily Credential과 검색 한도
- Hosted Chat 세션 ID와 Memory 키 매핑
- BE2/BE3 Tool의 실제 workflow ID
- 스케줄 실행 시간과 timezone
- 최종 응답의 출처 표시 형식
