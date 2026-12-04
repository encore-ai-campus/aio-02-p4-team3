# ConnectJob (커넥트잡)

> 자연어 질의 하나로 **기업 정보 · 재무 분석 · 채용공고 추천**까지 제공하는 n8n 기반 멀티 에이전트 서비스

<!-- TODO: 데모 GIF 또는 Hosted Chat 캡처 이미지 -->
<!-- ![demo](docs/images/demo.gif) -->

## 프로젝트 소개

ConnectJob은 사용자의 자연어 질의를 해석해 기업 정보, 재무 정보, 채용공고를 검색하고, 기업 분석과 직무 적합 공고 추천을 돌려주는 서비스입니다. 별도의 프론트엔드·백엔드 서버 없이 **n8n 워크플로우**와 **n8n Hosted Chat**만으로 동작합니다.

## 로컬 개발 환경

Docker Compose 기반의 로컬 실행 틀을 제공합니다. 실행 방법은 [로컬 실행 문서](docs/LOCAL_SETUP.md)를 참고하세요.

```powershell
Copy-Item .env.example .env
docker compose up -d
```

n8n은 [http://localhost:5678](http://localhost:5678)에서 실행됩니다.

## 팀 역할

| 역할 | 담당자 | 주요 담당 |
|---|---|---|
| PM | 최경락 | 전체 구조, 공통 계약, 실행 환경, 통합 및 최종 검수 |
| BE1 | 백승주 | Core Agent, Hosted Chat, Tavily 검색, 대화 흐름 및 결과 통합 |
| BE2 | 박동준 | 기업·재무 정보 조회, 기업 분석, DB 구조 및 데이터 관리, 교육용 공고 1회 생성 |
| BE3 | 노지훈 | 채용공고 수집·정규화, 임베딩, 벡터 검색 및 공고 추천 |

## 현재 저장소 구성

```text
ConnectJob/
├── compose.yaml              # 로컬 n8n 실행 환경
├── .env.example              # 환경변수 예시
├── docs/
│   ├── ConnectJob_PRD.md     # 개발 요구사항
│   ├── LOCAL_SETUP.md        # 로컬 실행 방법
│   ├── 01_NoCode_Workflow_Design_Draft.md
│   ├── 02_RAG_Architecture_Design_Draft.md
│   └── 03_Workflow_Execution_Result_Draft.md
├── mock/
│   ├── README.md             # 공통 계약과 Mock 사용 가이드
│   ├── common-input-contract.json
│   ├── common-output-contract.json
│   ├── inputs/               # BE2·BE3 호출 입력 예시
│   └── expected/             # 예상 응답 예시
└── workflows/
    ├── README.md             # 워크플로우 관리 규칙
    ├── be1-main-skeleton.json # BE1 Main Workflow 뼈대
    ├── be2-company-agent-skeleton.json # BE2 기업 분석 Sub-workflow 뼈대
    └── be3-job-rag-skeleton.json # BE3 채용공고 RAG Sub-workflow 뼈대
```

현재는 문서와 로컬 실행 기반, BE1 Main 및 BE2·BE3 Sub-workflow 스켈레톤이 있습니다. 외부 API·DB·임베딩·벡터 검색 같은 실제 구현은 아직 연결하지 않았습니다.

### 현재 구현된 항목

- 프로젝트 README와 개발 PRD
- Docker Compose 기반 로컬 실행 틀
- 환경변수 예시 파일
- 워크플로우 파일을 저장할 폴더와 관리 규칙
- BE1 Main Workflow의 n8n 노드·연결 스켈레톤
- BE2 기업·재무 분석 Sub-workflow의 분기 스켈레톤
- BE3 채용공고 RAG Sub-workflow의 검색·수집·적재 분기 스켈레톤

### 아직 구현되지 않은 항목

- BE2·BE3 실제 API·DB 연동
- Supabase 스키마와 실제 Credential
- 기업·재무 API 연동
- 채용공고 수집·정규화·임베딩·검색 로직

## 산출물 초안

현재 단계에서는 아래 세 문서를 초안으로 작성해 두었습니다. 실제 워크플로우가 구현되면 설계 내용과 실행 결과를 갱신합니다.

1. [노코드 워크플로우 설계서](docs/01_NoCode_Workflow_Design_Draft.md)
2. [RAG 아키텍처 설계서](docs/02_RAG_Architecture_Design_Draft.md)
3. [워크플로우 실행 결과서](docs/03_Workflow_Execution_Result_Draft.md)

**이런 질문에 답합니다**

- "삼성전자 최근 뉴스 알려줘" → 웹 검색 기반 기본 정보
- "A기업 최근 3년 영업이익 추이 분석해줘" → 공식 기업·재무 데이터 분석
- "A기업이랑 비슷한 기업 찾아줘" → 유사 기업 검색·비교
- "신입 백엔드 개발자 공고 추천해줘" → 채용공고 RAG 검색
- "A기업 분석하고 지원할 만한 공고도 알려줘" → 기업 분석 + 공고 추천 복합 처리

## 목표 시스템 구조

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

- **BE1 (Core Agent)**: 사용자 질의 해석, 라우팅, 응답 통합
- **BE2 (Company Research)**: 기업·재무 도메인 처리, 전체 DB 스키마·권한·마이그레이션 관리
- **BE3 (Job RAG)**: BE2가 1회 생성한 공고의 수집·정규화·임베딩·RAG 검색
- BE2와 BE3는 n8n Sub-workflow로 제공되고, BE1이 Tool 형태로 호출합니다.

### 라우팅 기준

| 사용자 요청 | 호출 대상 |
|---|---|
| 기본 기업정보 · 최근 뉴스 | Tavily |
| 공식 기업정보 · 재무 분석 | BE2 |
| 유사 기업 · 기업 비교 | BE2 |
| 채용공고 검색 · 추천 | BE3 |
| 기업 + 채용공고 복합 분석 | BE2 + BE3 |

BE2가 미연동·실패하면 Tavily 결과와 한계를 반환하고, BE3가 미연동·실패하면 채용공고 기능의 제한을 명시합니다.

## 목표 기술 스택

| 구분 | 사용 기술 |
|---|---|
| Workflow | n8n |
| UI | n8n Hosted Chat |
| Database | Supabase PostgreSQL |
| Vector Search | Supabase pgvector |
| Web Search | Tavily Search |
| 기업·재무 데이터 | 금융위원회 기업정보 API 계열 (예정) |
| 채용공고 | BE2가 1회 생성한 교육용 가상 HTML/JSON |
| 배포 | 로컬 n8n 또는 Docker |

## 구현 예정 워크플로우

### BE1 — Core Agent

Hosted Chat 입력 → 입력 정규화·`trace_id` 생성 → AI Agent(의도 분류·Tool 선택) → 결과 통합 → 응답

- 구성: `Chat Trigger`, `AI Agent`, `Chat Model`, `Simple Memory`, `Tavily Search`, `Company Agent Tool`, `Job RAG Tool`, `Respond to Chat`
- 세션별 대화 기억과 후속 질문 처리
- BE2·BE3 선택 호출 및 최종 응답·오류 처리

### BE2 — Company Research

| Sub-workflow | 역할 |
|---|---|
| `BE2-AGENT` | 기업 조회 · 분석 · 유사 기업 검색 |
| `COMPANY-COLLECT` | 기업 기본정보 수집 · 정규화 · 저장 |
| `FINANCIAL-COLLECT` | 재무정보 수집 · 정규화 · 저장 |

- 기업 식별자 기준 중복 방지, 재무 기준일·금액 단위 보존
- 파생 지표(매출액·영업이익 등)는 SQL/Code로 계산하고, LLM은 해석·설명에만 사용
- 조회 결과에 출처와 기준일 포함

### BE3 — Job RAG

| Sub-workflow | 역할 |
|---|---|
| `BE3-AGENT` | 자연어 공고 검색 · 추천 |
| `JOB-CRAWL-INGEST` | HTML 수집 · 정규화 · 청킹 · 임베딩 · 적재 |
| `JOB-SEARCH` | Metadata 필터 + Vector Search |

가상 공고 JSON·HTML 생성은 BE2가 초기 데이터 준비 단계에서 1회 수행한다. BE3는 전달받은 공고를 적재하고 검색·추천하는 역할만 담당한다.

- 모든 공고에 교육용 가상 데이터임을 표시
- `job_id` + `content_hash` 기반 중복 방지, 신규·변경·마감 공고 증분 처리
- 직무·경력·지역·고용형태·모집 상태 필터
- 공고 원문 링크, 추천 근거, 유사도 반환
- 스케줄 실행과 수동 재실행 지원


