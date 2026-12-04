# 통합 Mock 데이터 가이드

이 폴더는 BE1·BE2·BE3를 통합하기 전에 공통 입력·출력 계약을 확인하고, 각 Sub-workflow를 단독으로 테스트하기 위한 JSON Mock 데이터 모음이다.

이 폴더의 JSON은 실제 n8n Workflow 파일이 아니다. `Execute Workflow Trigger`로 시작하는 BE2·BE3 스켈레톤에 전달할 입력 예시이며, API Key·DB 비밀번호·개인정보를 포함하지 않는다.

## 폴더 구조

```text
mock/
├── README.md
├── common-input-contract.json
├── common-output-contract.json
├── inputs/
│   ├── be2-company-lookup.json
│   ├── be2-financial-analysis.json
│   ├── be2-similar-companies.json
│   ├── be3-job-search.json
│   ├── be3-job-generate.json
│   └── be3-job-ingest.json
├── expected/
│   ├── be2-placeholder-response.json  # 기업 분석 성공 응답 예시
│   ├── be3-placeholder-response.json  # 채용공고 검색 성공 응답 예시
│   └── partial-failure-response.json
└── scenarios/
    ├── README.md
    ├── 00-user-question.json
    ├── 01-be1-normalized-input.json
    ├── 02-be2-company-response.json
    ├── 03-be3-job-response.json
    └── 04-be1-final-response.json
```

## 공통 입력 계약

BE1이 BE2·BE3를 호출할 때 기본적으로 아래 구조를 사용한다.

```json
{
  "trace_id": "trace-mock-001",
  "request_id": "request-mock-001",
  "source": "chat",
  "requested_at": "2026-12-04T09:00:00.000Z",
  "session_id": "session-mock-001",
  "payload": {
    "query": "사용자 질의",
    "company_name": null,
    "company_id": null,
    "operation": "search",
    "filters": {}
  },
  "options": {
    "dry_run": true,
    "top_k": 5
  }
}
```

### 필드 규칙

| 필드 | 규칙 |
|---|---|
| `trace_id` | BE1부터 하위 Workflow까지 유지한다. |
| `request_id` | 하나의 호출을 식별한다. |
| `source` | `chat`, `schedule`, `manual` 중 하나를 사용한다. |
| `payload.query` | 사용자의 자연어 질의다. 문자열로 보낸다. |
| `payload.operation` | 아래 작업 유형 표의 값을 사용한다. |
| `payload.filters` | 검색 조건이 없으면 빈 객체를 보낸다. |
| `options.dry_run` | Mock·스켈레톤 실행 시 `true`로 둔다. |
| `options.top_k` | 검색 결과 개수의 기본값이다. |

### 작업 유형 값

| 담당 | `operation` | 사용 목적 |
|---|---|---|
| BE2 | `company_lookup` | 기업 기본정보 조회 |
| BE2 | `financial_analysis` | 재무정보 조회·분석 |
| BE2 | `similar_companies` | 유사 기업 검색 |
| BE3 | `search` | 채용공고 검색·추천 |
| BE3 | `generate` | 교육용 가상 공고 생성 |
| BE3 | `ingest` | HTML 수집·정규화·임베딩·적재 |

## 공통 출력 계약

모든 Sub-workflow는 성공·실패 여부와 관계없이 아래 외곽 구조를 유지한다.

```json
{
  "ok": true,
  "trace_id": "trace-mock-001",
  "workflow_id": "BE3-AGENT",
  "data": {},
  "warnings": [],
  "evidence": [],
  "error": null,
  "metrics": {
    "duration_ms": 0
  }
}
```

`ok=false`인 경우에도 `trace_id`, `workflow_id`, `warnings`, `error`를 생략하지 않는다.

## n8n에서 Mock 사용하는 방법

### 방법 1. BE1에서 실제 Sub-workflow 호출

1. BE2 또는 BE3 스켈레톤을 n8n에 Import한다.
2. Sub-workflow를 저장하고 Workflow ID를 확인한다.
3. BE1의 `기업 분석 도구 (BE2 연결 자리)` 또는 `채용공고 검색 도구 (BE3 연결 자리)`에 Workflow ID를 입력한다.
4. `inputs/`의 JSON을 참고하여 BE1 질의를 만든다.
5. 결과가 `expected/`의 실제 데이터 형태와 같은지 확인한다.

### 방법 2. Sub-workflow를 단독으로 확인

Execute Workflow Trigger는 다른 Workflow에서 호출될 때 입력을 받는다. 단독 확인이 필요한 경우 임시 테스트 Workflow를 만든다.

```text
Manual Trigger
→ Edit Fields 또는 Code
→ Execute Workflow
→ BE2 또는 BE3 스켈레톤
```

`Edit Fields` 또는 `Code` 노드에 `inputs/`의 JSON을 넣고, `Execute Workflow` 노드에서 대상 Sub-workflow를 선택한다.

### Code 노드에 Mock 입력 넣기

```javascript
return [
  {
    json: {
      trace_id: 'trace-mock-001',
      request_id: 'request-mock-001',
      source: 'manual',
      requested_at: new Date().toISOString(),
      payload: {
        query: '백엔드 신입 채용공고 추천해줘',
        operation: 'search',
        filters: {
          position: 'backend',
          experience: 'entry'
        }
      },
      options: {
        dry_run: true,
        top_k: 5
      }
    }
  }
];
```

## 통합 시 확인할 항목

- [ ] BE1이 `payload.query`를 보낸다.
- [ ] BE1이 올바른 `payload.operation`을 보낸다.
- [ ] BE2·BE3가 `trace_id`를 그대로 반환한다.
- [ ] 성공 결과가 `data` 아래에 들어간다.
- [ ] 경고가 `warnings` 배열에 들어간다.
- [ ] 오류가 `error.code`, `error.message`, `error.retryable` 구조를 가진다.
- [ ] 검색 결과는 `options.top_k`를 반영한다.
- [ ] API Key와 DB 비밀번호가 Mock JSON에 포함되지 않는다.
- [ ] 실제 API 연결 전 `dry_run=true`로 스켈레톤 흐름을 먼저 확인한다.

## End-to-End 실행 예시

하나의 복합 질문이 BE1·BE2·BE3를 거쳐 최종 응답으로 합쳐지는 예시는 [`scenarios/README.md`](scenarios/README.md)를 참고한다.

```text
삼성전자를 분석하고 지원할 만한 백엔드 신입 채용공고도 추천해줘.
```

단계별 파일에는 사용자 입력, BE1 정규화, BE2 응답, BE3 응답, BE1 최종 통합 응답이 순서대로 들어 있다.

## Mock 데이터의 한계

- Mock은 실제 기업 API 응답이나 실제 채용공고를 대신하지 않는다.
- `dry_run=true`에서는 외부 API·DB·임베딩 연결 여부를 검증할 수 없다.
- 실제 통합 전에는 Credential, Workflow ID, DB 스키마, 응답 필드명을 별도로 확인해야 한다.
