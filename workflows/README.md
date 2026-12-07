# n8n 워크플로우

이 폴더에 n8n에서 내보낸 워크플로우 JSON과 Mock Sub-workflow를 역할별 하위 폴더로 저장합니다.

현재는 BE1 Main과 BE2·BE3 Sub-workflow의 스켈레톤 JSON이 있습니다. 외부 API, DB, 임베딩·벡터 검색은 아직 연결하지 않았습니다.

## 추가 방법

1. n8n에서 워크플로우를 만듭니다.
2. 워크플로우 메뉴에서 `Download` 또는 `Export`를 선택합니다.
3. JSON 파일을 이 폴더에 저장합니다.
4. 팀원이 n8n 화면에서 `Import from File`로 불러옵니다.

Compose를 실행하면 이 폴더가 컨테이너의 `/files/workflows`에 읽기 전용으로 연결됩니다. n8n이 파일을 자동으로 import하지는 않습니다.

## 폴더 구조

```text
workflows/
├── main/
│   └── be1-main-orchestrator.json       # 사용자 입력·의도 분류·응답 통합
├── agents/
│   ├── be2-company-analysis-agent.json  # 기업정보·재무·유사기업 분석
│   └── be3-job-rag-agent.json           # 채용공고 검색·RAG
├── data-pipelines/
│   ├── p4-01-company-data-seed.json     # 기업 기본정보 적재
│   ├── p4-02-virtual-job-seed.json      # 가상 채용공고 생성
│   ├── p4-03-company-lookup.json        # 기업 기본정보 조회
│   └── p4-04-company-links.json         # 뉴스·지도 검색 링크
└── integrations/
    └── tavily-web-search.json           # Tavily 검색 연동
```

실제 n8n 연결에 사용하는 파일은 `main/`, `agents/`, `data-pipelines/`, `integrations/`에 둡니다.

## 통합 Mock 데이터

공통 입력 계약과 담당별 테스트 JSON은 저장소 루트의 [`mock/`](../mock/) 폴더에 있습니다.

- `mock/common-input-contract.json`: BE1이 BE2·BE3에 전달하는 기본 입력 구조
- `mock/inputs/`: 기업정보·재무·유사기업·공고검색·공고생성·수집적재 입력 예시
- `mock/expected/`: 스켈레톤 상태와 부분 실패의 예상 출력 예시

BE2·BE3를 단독 테스트할 때는 `mock/inputs/`의 JSON을 임시 Code 노드 또는 Edit Fields 노드의 입력으로 사용합니다. 자세한 실행 방법은 `mock/README.md`를 참고합니다.

각 워크플로우의 노드명은 처음 보는 사람도 흐름을 알 수 있도록 한글로 작성했고, Sticky Note에 입력 계약·구현 위치·담당 범위를 설명했습니다.

BE2와 BE3는 `Execute Workflow Trigger`로 시작하는 Sub-workflow 형태입니다. BE1의 Workflow Tool에서 각각 호출할 수 있지만, 현재는 실제 API·DB·벡터 검색 로직이 비어 있으므로 응답에 스켈레톤 상태가 표시됩니다.

BE1은 Chat Model Credential과 Tavily/BE2/BE3 Workflow Tool ID를 설정해야 실제로 호출할 수 있습니다.

## 스켈레톤 흐름

### BE2 기업 분석

`Sub-workflow 입력 받기` → `입력 정규화 및 요청 유형 확인` → 기업 기본정보/재무 분석/유사 기업 분기 → `BE2 공통 응답 만들기`

- 기업 기본정보 분기: 기업 조회 로직을 넣는 자리
- 재무 분석 분기: 재무 조회와 파생 지표 계산 로직을 넣는 자리
- 유사 기업 분기: 유사 기업 검색 로직을 넣는 자리

### BE3 채용공고 RAG

`Sub-workflow 입력 받기` → `입력 정규화 및 작업 유형 확인` → 검색/수집·적재 분기 → `BE3 공통 응답 만들기`

- 검색 분기: metadata 필터와 벡터 검색을 넣는 자리
- 수집·적재 분기: BE2가 1회 생성한 JSON·HTML 또는 외부 HTML을 정규화 → 청킹 → 임베딩 → 벡터 DB에 적재

## 파일 이름 규칙

- 접두사: 담당 영역을 나타내는 `be1`, `be2`, `be3`, `p4-01` 형식을 사용합니다.
- 역할명: `orchestrator`, `company-analysis-agent`, `job-rag-agent`, `company-lookup`처럼 동작을 드러냅니다.
- 구분자: 영문 소문자와 하이픈(`-`)을 사용합니다.

워크플로우 JSON에는 API key, OAuth secret, DB password를 저장하지 않습니다. Credential은 n8n 화면에서 별도로 생성합니다.
