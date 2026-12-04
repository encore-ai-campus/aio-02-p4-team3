# End-to-End 실행 예시

이 폴더는 하나의 사용자 질문이 BE1·BE2·BE3를 거쳐 최종 답변으로 통합되는 과정을 단계별 JSON으로 보여준다.

> 주의: 아래 파일은 실제 외부 API나 DB를 호출해 얻은 증거가 아니다. 통합 테스트 문서와 발표 자료에서 사용할 수 있도록, **정상적으로 실행되었다고 가정한 예시 데이터**다. 회사명·재무 수치·채용공고는 교육용 Mock 값이다.

## 시나리오 질문

```text
삼성전자를 분석하고 지원할 만한 백엔드 신입 채용공고도 추천해줘.
```

## 실행 흐름

```text
사용자 질문
  ↓
BE1 입력 정규화
  ↓
BE1 Agent가 복합 질의로 판단
  ├─→ BE2 기업 분석 Sub-workflow
  └─→ BE3 채용공고 RAG Sub-workflow
          ↓
BE1 결과 통합
  ↓
최종 답변 반환
```

## 단계별 파일

| 순서 | 파일 | 의미 |
|---:|---|---|
| 0 | `00-user-question.json` | Chat Trigger가 받은 사용자 질문 |
| 1 | `01-be1-normalized-input.json` | BE1이 만든 공통 입력 계약과 하위 호출 계획 |
| 2 | `02-be2-company-response.json` | BE2 기업 분석 성공 응답 |
| 3 | `03-be3-job-response.json` | BE3 채용공고 검색 성공 응답 |
| 4 | `04-be1-final-response.json` | BE1이 두 결과를 통합한 최종 응답 |

## 통합 시 확인할 연결

- 모든 단계에서 `trace_id`가 동일하게 유지되는지 확인한다.
- BE1이 BE2에는 `company_lookup`, BE3에는 `search`를 각각 전달하는지 확인한다.
- `company_and_job_recommendation`은 BE1 내부의 복합 요청 표시이며, 하위 Workflow에는 각 담당 값으로 나누어 전달한다.
- BE2·BE3 응답의 `workflow_id`가 각각 `BE2-AGENT`, `BE3-AGENT`인지 확인한다.
- BE2 결과는 `data.company_analysis`에 들어간다.
- BE3 결과는 `data.job_recommendations`에 들어간다.
- BE3가 실패하면 BE2 결과는 유지하고 BE1이 `PARTIAL_FAILURE`로 반환해야 한다.
- 최종 답변에는 기업 분석 근거와 채용공고 추천 근거가 모두 포함되어야 한다.

## n8n에서 재현하는 방법

1. `00-user-question.json`의 질문을 Chat Trigger에 입력한다.
2. BE1의 정규화 결과가 `01-be1-normalized-input.json`과 같은 구조인지 확인한다.
3. BE2와 BE3를 각각 실행하고 결과 구조를 비교한다.
4. BE1의 통합 Code 노드가 두 응답을 합쳐 `04-be1-final-response.json`과 같은 구조를 반환하는지 확인한다.
5. 실제 API·DB·RAG 연결 후에는 이 예시의 Mock 수치와 실제 결과를 교체한다.
