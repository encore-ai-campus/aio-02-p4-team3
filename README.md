<div align="center">

<h1>🔎 ConnectJob</h1>

<h3>자연어 질문 하나로, 기업 분석부터 채용공고 추천까지.</h3>

<p>
  <img src="https://img.shields.io/badge/n8n-EA4B71?logo=n8n&logoColor=white" alt="n8n">
  <img src="https://img.shields.io/badge/Multi--Agent%20Workflow-8B5CF6?logo=workflow&logoColor=white" alt="Multi-Agent Workflow">
  <img src="https://img.shields.io/badge/RAG-6C5CE7?logo=databricks&logoColor=white" alt="RAG">
  <img src="https://img.shields.io/badge/Supabase-3ECF8E?logo=supabase&logoColor=white" alt="Supabase">
</p>

</div>

> 기업 정보·재무 분석·채용공고 추천을 하나의 대화 흐름으로 연결하는 n8n 기반 멀티 에이전트 서비스입니다.

<p align="center">
  <img src="docs/images/connectjob-overview.svg" alt="사용자 질문이 질의 오케스트레이터를 거쳐 기업·재무 분석과 채용공고 RAG로 분기되는 ConnectJob 구조" width="860">
</p>

<br>

## 목차

### 🎤 발표

1. [프로젝트 개요](#프로젝트-개요)
2. [팀원 소개](#팀원-소개)
3. [주요 기능](#주요-기능)
4. [챗봇 UI](#챗봇-ui)
5. [채용공고 탐색 프론트](#채용공고-탐색-프론트)
6. [서비스 동작 방식](#서비스-동작-방식)
7. [챗봇과 채용공고 프론트의 발표 활용](#챗봇과-채용공고-프론트의-발표-활용)
8. [워크플로우 구성](#워크플로우-구성)
9. [공통 데이터 계약](#공통-데이터-계약)
10. [기술 구성](#기술-구성)

### 🛠️ 프로젝트 문서

1. [빠른 시작](#빠른-시작)
2. [산출물](#산출물)
3. [저장소 구조](#저장소-구조)
4. [관련 문서](#관련-문서)

<br>

## 프로젝트 개요

ConnectJob은 사용자의 자연어 질문을 하나의 진입점에서 받아 질문의 의도를 분류하고, 필요한 전문 워크플로우를 호출합니다.

기업·재무 분석과 채용공고 검색을 각각 독립된 에이전트로 분리해 역할을 명확하게 나누고, 공통 JSON 계약으로 각 워크플로우의 입력과 결과를 연결합니다.

### 핵심 설계 원칙

| 원칙 | 내용 |
|---|---|
| 단일 진입점 | 사용자는 n8n Hosted Chat에서 자연어 질문 하나로 요청 |
| 기능별 분리 | 질의 오케스트레이터, 기업·재무 분석, 채용공고 RAG를 독립 워크플로우로 구성 |
| 계약 기반 연결 | `trace_id`, `operation`, `payload`, `evidence`를 포함한 공통 JSON 계약 사용 |
| 근거 기반 응답 | 검색 결과에 출처, 기준일, 추천 근거와 유사도 포함 |
| 데이터 역할 분리 | 기업·재무 분석 에이전트는 초기 공고 데이터를 준비하고, 채용공고 RAG 에이전트는 검색 가능한 형태로 가공 |

<br>

## 팀원 소개

<table>
  <thead>
    <tr>
      <th width="22%" align="center">담당 영역</th>
      <th width="18%" align="center">담당자</th>
      <th align="left">주요 담당</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center">PM</td>
      <td align="center">최경락</td>
      <td>전체 구조, 공통 계약, 실행 환경, 통합 및 최종 검수</td>
    </tr>
    <tr>
      <td align="center">질의 오케스트레이터</td>
      <td align="center">백승주</td>
      <td>Hosted Chat, 질의 해석, Tavily 검색, 대화 흐름 및 결과 통합</td>
    </tr>
    <tr>
      <td align="center">기업·재무 분석</td>
      <td align="center">박동준</td>
      <td>기업·재무 정보 조회, 기업 분석, DB 구조·데이터 관리, 교육용 공고 1회 생성</td>
    </tr>
    <tr>
      <td align="center">채용공고 RAG</td>
      <td align="center">노지훈</td>
      <td>채용공고 수집·정규화, 임베딩, 벡터 검색 및 공고 추천</td>
    </tr>
  </tbody>
</table>

<br>

## 주요 기능

| 기능 | 처리 내용 | 결과 |
|---|---|---|
| 자연어 질의 해석 | 질문의 목적과 필요한 데이터 유형 분류 | 필요한 전문 워크플로우 선택 |
| 기본 웹 검색 | 질의 오케스트레이터 내부에서 Tavily 호출 | 기업 기본정보·최근 뉴스와 출처 제공 |
| 기업·재무 분석 | 기업 식별, 기업정보·재무정보 조회, 지표 계산 및 해석 | 기업 분석 결과와 기준일·출처 제공 |
| 유사 기업 비교 | 기업 속성과 재무 기준 비교 | 유사 기업 및 비교 근거 제공 |
| 채용공고 수집·적재 | 공고 HTML/JSON 수집, 정규화, 청킹, 임베딩 | 검색 가능한 공고 데이터 구성 |
| 채용공고 검색·추천 | Metadata 필터와 Vector Search 결합 | 직무·경력·지역 조건에 맞는 공고 추천 |
| 채용공고 탐색 프론트 | 검색·필터·페이지네이션으로 RAG 결과 시각화 | 사용자가 추천 공고를 비교하고 상세 분석으로 이동 |
| 복합 질문 처리 | 기업·재무 분석과 채용공고 검색을 함께 호출 | 기업 분석과 지원 공고를 하나의 응답으로 통합 |

> [!IMPORTANT]
> 교육용 가상 공고는 기업·재무 분석 에이전트가 초기 데이터 준비 단계에서 **1회 생성**합니다. 채용공고 RAG 에이전트는 생성하지 않고, 전달받은 공고를 수집·정규화·검색합니다.

<br>

## 챗봇 UI

챗봇 UI는 ConnectJob의 첫 번째 진입점입니다. 사용자는 기업명, 관심 직무, 보유 기술 또는 궁금한 질문을 자연어로 입력하고, 질의 오케스트레이터가 필요한 전문 워크플로우를 선택합니다.

<p align="center">
  <img src="docs/images/connectjob-chatbot.png" alt="ConnectJob 자연어 질의 챗봇 UI" width="860">
</p>

### 챗봇의 역할

| 사용자 입력 | 연결되는 기능 | 결과 |
|---|---|---|
| 기업 정보 질문 | Tavily 또는 기업·재무 분석 에이전트 | 기업 정보·뉴스·재무 분석 |
| 관심 직무 질문 | 채용공고 RAG 에이전트 | 직무에 맞는 채용공고 추천 |
| 보유 기술 기반 질문 | 채용공고 RAG + 추천 근거 | 기술·역량과 공고 요구사항 비교 |
| 기업과 공고를 함께 묻는 질문 | 기업·재무 분석 + 채용공고 RAG | 기업 분석과 지원 공고를 통합한 응답 |

예시 질문은 다음과 같습니다.

```text
모아테크 회사 정보 알려줘
Python을 배웠는데 어떤 공고가 맞을까?
서울 지역 신입 데이터 분석 공고 중 SQL을 요구하는 공고를 추천해줘.
```

챗봇은 답변을 생성하는 화면에 그치지 않고, `trace_id`, 출처, 추천 근거, 경고 정보를 포함한 공통 JSON 결과를 사용자 응답으로 변환하는 서비스의 단일 진입점입니다.

<br>

## 채용공고 탐색 프론트

ConnectJob은 n8n Hosted Chat을 핵심 진입점으로 사용하면서, 채용공고 검색·추천 결과를 사용자가 한눈에 탐색할 수 있는 별도 프론트를 함께 제공합니다.

이 화면은 단순한 공고 목록이 아니라 채용공고 RAG의 결과를 시각화하는 사용자 경험 레이어입니다. 사용자는 검색어·직무·지역·기술 역량으로 공고를 좁혀보고, 이후 공고 상세·추천 근거·기업 분석으로 이동할 수 있습니다.

<p align="center">
  <img src="docs/images/connectjob-job-discovery.png" alt="ConnectJob 채용공고 탐색 프론트 화면" width="860">
</p>

### 프론트의 역할

| 화면 요소 | 연결되는 기능 | 발표에서 설명할 포인트 |
|---|---|---|
| 검색어·직무·지역·기술 필터 | 채용공고 RAG의 Metadata Filter | 구조화 조건과 자연어 검색을 함께 사용 |
| 공고 카드·태그·모집 기간 | 정규화된 채용공고 데이터 | 공고 원문을 사용자 친화적인 카드로 변환 |
| 추천공고 목록 | Vector Search + 추천 Agent | 단순 키워드 검색이 아닌 직무·역량 기반 추천 |
| 공고 상세 보기 | 원문 링크·추천 근거·기업 분석 연결 | 검색 결과를 지원 판단으로 확장 |
| 가상 공고 안내 | 교육용 데이터 정책 | 실제 채용 지원 서비스가 아님을 명확히 고지 |

> 화면에 표시되는 채용공고는 교육용 가상 데이터입니다. 실제 채용 여부와 무관하며, 지원 접수 기능을 제공하지 않습니다.

<br>

## 서비스 동작 방식

```mermaid
flowchart TB
    A[1. 자연어 질문 입력] --> B[2. 질의 오케스트레이터]
    B --> C{3. 질문 유형 분류}
    C -->|기본 기업정보·뉴스| D[Tavily 웹 검색]
    C -->|기업·재무 분석| E[기업·재무 분석 에이전트]
    C -->|채용공고 검색·추천| F[채용공고 RAG 에이전트]
    C -->|기업 + 공고 복합 질문| G[기업·재무 분석 + 채용공고 RAG]
    D --> H[4. 결과 통합 및 근거 정리]
    E --> H
    F --> H
    G --> H
    H --> I[5. 최종 응답]
```

| 단계 | 담당 구성 | 처리 내용 |
|---|---|---|
| 1. 질문 입력 | n8n Hosted Chat | 사용자의 자연어 질문 수신 |
| 2. 질문 해석 | 질의 오케스트레이터 | 질문 정규화, `trace_id` 생성, 의도 분류 |
| 3. 전문 처리 | 각 에이전트 | 기업·재무 조회, 웹 검색, 채용공고 RAG 실행 |
| 4. 결과 통합 | 질의 오케스트레이터 | 결과, 출처, 경고, 추천 근거 통합 |
| 5. 응답 | n8n Hosted Chat | 사용자가 이해할 수 있는 형태로 최종 결과 전달 |

<br>

## 챗봇과 채용공고 프론트의 발표 활용

발표에서는 챗봇으로 자연어 질문을 시작한 뒤, 채용공고 탐색 프론트로 결과를 확장하는 흐름으로 시연합니다.

```text
챗봇에 기업·직무·보유 기술 질문 입력
    ↓
BE1 질의 오케스트레이터가 의도 분류
    ↓
BE2 기업·재무 분석 또는 BE3 채용공고 RAG 호출
    ↓
채용공고 탐색 프론트에서 필터·추천 목록 확인
    ↓
공고의 요구 역량과 추천 이유 확인
    ↓
기업 분석·유사 기업·최근 뉴스로 확장
```

발표의 핵심 메시지는 **챗봇이 자연어로 의도를 파악하고, 전문 에이전트가 분석한 결과를 채용공고 탐색 화면에서 사용자가 비교·검증한다**는 것입니다. 챗봇은 질의의 진입점이고, 채용공고 프론트는 추천 결과를 탐색하는 보조 UI입니다.

<br>

## 워크플로우 구성

### 질의 오케스트레이터

`Hosted Chat 입력` → `입력 정규화·trace_id 생성` → `AI Agent 의도 분류` → `Tool 호출` → `결과 통합` → `최종 응답`

| 구성 | 역할 |
|---|---|
| `Chat Trigger` | 사용자 질문 수신 |
| `AI Agent` | 의도 분류 및 Tool 선택 |
| `Tavily Search` | 기본 기업정보·최근 뉴스 검색 |
| `Company Agent Tool` | 기업·재무 분석 에이전트 호출 |
| `Job RAG Tool` | 채용공고 RAG 에이전트 호출 |
| `Simple Memory` | 세션 대화 기억 |
| `Respond to Chat` | 최종 결과 전달 |

### 기업·재무 분석 에이전트

| 세부 워크플로우 | 역할 |
|---|---|
| 기업 분석 에이전트 | 기업 조회·분석·유사 기업 검색 |
| 기업정보 수집 | 기업 기본정보 수집·정규화·저장 |
| 재무정보 수집 | 재무정보 수집·정규화·저장 |
| 초기 공고 데이터 | 교육용 가상 공고 HTML/JSON 1회 생성 |

기업 식별자 기준 중복을 관리하고 재무 기준일과 금액 단위를 보존합니다. 파생 지표는 SQL 또는 Code로 계산하고, LLM은 계산 결과의 해석과 설명을 담당합니다.

### 채용공고 RAG 에이전트

| 세부 워크플로우 | 역할 |
|---|---|
| 채용공고 검색 에이전트 | 자연어 채용공고 검색·추천 |
| 채용공고 수집·적재 | HTML/JSON 수집·정규화·청킹·임베딩·적재 |
| 채용공고 검색 | Metadata 필터 + Vector Search |

기업·재무 분석 에이전트가 1회 생성한 교육용 공고 또는 전달받은 공고 원문을 검색 가능한 형태로 가공합니다.

- 모든 공고에 교육용 가상 데이터 여부 표시
- `job_id`와 `content_hash` 기반 중복 방지
- 직무·경력·지역·고용형태·모집 상태 필터
- 공고 원문 링크, 추천 근거, 유사도 반환

<br>

## 공통 데이터 계약

전문 워크플로우 간 통신은 아래 공통 필드를 기준으로 합니다.

| 구분 | 필드 | 의미 |
|---|---|---|
| 추적 | `trace_id`, `request_id` | 한 질문에서 발생한 전체 호출 추적 |
| 라우팅 | `agent`, `operation` | 호출 대상과 작업 유형 식별 |
| 입력 | `payload` | 기업명, 질문, 검색 조건 등 도메인 입력 |
| 결과 | `ok`, `data` | 성공 여부와 도메인 결과 |
| 근거 | `evidence` | 출처, 기준일, 원문 링크, 추천 근거 |
| 운영 | `metrics`, `warnings` | 처리 시간, 결과 수, 제한사항 |

상세 계약은 [공통 입력 계약](mock/common-input-contract.json), [공통 출력 계약](mock/common-output-contract.json), [Mock 인터페이스 가이드](mock/README.md)를 참고합니다.

<br>

## 기술 구성

| 구분 | 기술 | 역할 |
|---|---|---|
| Workflow | n8n | 질의 오케스트레이션과 전문 Sub-workflow 실행 |
| UI | n8n Hosted Chat + 채용공고 탐색 프론트 | 자연어 질의와 채용공고 검색·추천 결과 표시 |
| AI Orchestration | AI Agent · Simple Memory | 의도 분류, Tool 선택, 세션 문맥 유지 |
| Web Search | Tavily Search | 기본 기업정보와 최근 뉴스 검색 |
| Database | Supabase PostgreSQL | 기업·재무 데이터와 공고 원문 저장 |
| Vector Search | Supabase pgvector | 공고 청크 임베딩과 유사도 검색 |
| Runtime | Docker Compose | 로컬 n8n 및 데이터베이스 실행 환경 |

<br>

## 빠른 시작

### 준비

- Docker Desktop
- Git
- `.env.example`을 기반으로 한 환경변수 파일

### 실행

```powershell
Copy-Item .env.example .env
docker compose up -d
```

n8n: [http://localhost:5678](http://localhost:5678)

환경변수 설명과 실행 순서는 [로컬 실행 가이드](docs/local-setup.md)를 참고하세요.

<br>

## 산출물

1. [노코드 워크플로우 설계서](docs/01_NoCode_Workflow_Design_Draft.md)
2. [RAG 아키텍처 설계서](docs/02_RAG_Architecture_Design_Draft.md)
3. [워크플로우 실행 결과서](docs/03_Workflow_Execution_Result_Draft.md)

관련 자료:

- [ConnectJob PRD](docs/ConnectJob_PRD.md)
- [로컬 실행 가이드](docs/local-setup.md)
- [워크플로우 관리 가이드](workflows/README.md)
- [Mock 인터페이스 및 테스트 가이드](mock/README.md)

<br>

## 저장소 구조

```text
ConnectJob/
├── compose.yml                           # Docker Compose 실행 환경
├── .env.example                         # 환경변수 예시
├── docs/
│   ├── images/connectjob-overview.svg   # README 서비스 구조 애니메이션
│   ├── images/connectjob-chatbot.png    # 챗봇 UI 화면
│   ├── images/connectjob-job-discovery.png # 채용공고 탐색 프론트 화면
│   ├── ConnectJob_PRD.md                # 요구사항 정의
│   ├── local-setup.md                   # 로컬 실행 가이드
│   └── *_Draft.md                       # 설계서·실행 결과서
├── mock/                                # 공통 계약·입력·응답·시나리오
└── workflows/                           # n8n 워크플로우 정의
    ├── main/                            # BE1 메인 오케스트레이터
    ├── agents/                          # BE2·BE3 전문 에이전트
    ├── data-pipelines/                  # P4 데이터 적재·조회 파이프라인
    └── integrations/                    # Tavily 등 외부 연동
```

<br>

## 관련 문서

- [PRD](docs/ConnectJob_PRD.md)
- [노코드 워크플로우 설계서](docs/01_NoCode_Workflow_Design_Draft.md)
- [RAG 아키텍처 설계서](docs/02_RAG_Architecture_Design_Draft.md)
- [워크플로우 실행 결과서](docs/03_Workflow_Execution_Result_Draft.md)
- [Mock 인터페이스 가이드](mock/README.md)
- [워크플로우 관리 가이드](workflows/README.md)

