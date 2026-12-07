<div align="center">

<h1>🔎 ConnectJob</h1>

<h3>자연어 질문 하나로, 기업 정보부터 채용공고 추천까지.</h3>

<p>
  <img src="https://img.shields.io/badge/n8n-EA4B71?logo=n8n&logoColor=white" alt="n8n">
  <img src="https://img.shields.io/badge/Multi--Agent%20Workflow-8B5CF6?logo=workflow&logoColor=white" alt="Multi-Agent Workflow">
  <img src="https://img.shields.io/badge/RAG-6C5CE7?logo=databricks&logoColor=white" alt="RAG">
  <img src="https://img.shields.io/badge/Supabase-3ECF8E?logo=supabase&logoColor=white" alt="Supabase">
</p>

</div>

> 기업 기본정보 조회와 교육용 채용공고 추천을 하나의 대화로 연결하는 n8n 기반 멀티 에이전트 서비스입니다.

<p align="center">
  <img src="docs/images/connectjob-overview.svg" alt="질의 오케스트레이터가 기업 기본정보 조회와 채용공고 RAG를 연결하는 ConnectJob 구조" width="860">
</p>

<br>

## 목차

### 🎤 발표

1. [프로젝트 개요](#프로젝트-개요)
2. [팀원 소개](#팀원-소개)
3. [주요 기능](#주요-기능)
4. [챗봇 UI](#챗봇-ui)
5. [채용공고 데이터와 BE3 검색](#채용공고-데이터와-be3-검색)
6. [서비스 동작 방식](#서비스-동작-방식)
7. [워크플로우 구성](#워크플로우-구성)
8. [발표 시연 흐름](#발표-시연-흐름)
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

기업 기본정보 조회와 채용공고 검색을 각각 독립된 에이전트로 구성하고, 공통 JSON 계약으로 각 워크플로우의 입력과 결과를 연결합니다.

### 핵심 설계 원칙

| 원칙 | 내용 |
|---|---|
| 단일 진입점 | 사용자는 n8n Hosted Chat에서 자연어 질문 하나로 요청 |
| 기능별 분리 | BE1 질의 오케스트레이터, BE2 기업정보 조회, BE3 채용공고 RAG를 독립 워크플로우로 구성 |
| 계약 기반 연결 | `trace_id`, `operation`, `payload`, `evidence`를 포함한 공통 JSON 계약 사용 |
| 근거 기반 응답 | 확보한 출처와 추천 근거를 제공하고, 조회 결과가 없는 항목은 별도로 안내 |
| 데이터 역할 분리 | P4-01은 기업정보를 적재하고, P4-06은 기업별 교육용 공고를 생성하며, BE3는 공고를 벡터 검색 |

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
      <td align="center">기업정보·데이터 준비</td>
      <td align="center">박동준</td>
      <td>기업 기본정보 적재·조회, 뉴스·지도 링크, DB 관리, 교육용 공고 생성</td>
    </tr>
    <tr>
      <td align="center">채용공고 RAG</td>
      <td align="center">노지훈</td>
      <td>P4-06 채용공고 데이터 임베딩, 벡터 검색 및 공고 추천</td>
    </tr>
  </tbody>
</table>

<br>

## 주요 기능

| 기능 | 처리 내용 | 결과 |
|---|---|---|
| 자연어 질의 해석 | 질문의 목적과 필요한 데이터 유형 분류 | 필요한 전문 워크플로우 선택 |
| 기업 기본정보 조회 | BE2에서 Supabase 기업 데이터 조회 | 등록된 기업의 기본정보 제공 |
| 웹 검색 보완 | 내부에서 필요한 기업정보를 확인하기 어려울 때 Tavily 검색 | 공개 기업정보와 출처 제공 |
| 뉴스·지도 링크 | 기업명 또는 주소로 네이버 검색 링크 구성 | 관련 뉴스와 위치를 확인할 수 있는 링크 제공 |
| 채용공고 생성·벡터화 | P4-06 생성 공고의 정규화·청킹·임베딩 | BE3가 검색할 수 있는 벡터 데이터 구성 |
| 채용공고 검색·추천 | Metadata 필터와 Vector Search 결합 | 직무·경력·지역 조건에 맞는 공고 추천 |
| 복합 질문 처리 | 기업정보와 채용공고를 각각 조회 | 조회한 결과와 결과가 없는 항목을 한 응답에 표시 |

> [!IMPORTANT]
> P4-01은 금융위원회 기업 기본정보를 Supabase에 적재합니다. P4-06은 이 기업 데이터를 바탕으로 교육용 가상 채용공고를 생성합니다. 화면에 표시되는 공고는 프로젝트 시연용이며 실제 지원을 받지 않습니다.

<br>

## 챗봇 UI

챗봇 UI는 ConnectJob의 첫 번째 진입점입니다. 사용자는 기업명, 관심 직무, 보유 기술 또는 궁금한 질문을 자연어로 입력하고, 질의 오케스트레이터가 필요한 전문 워크플로우를 선택합니다.

<p align="center">
  <img src="docs/images/connectjob-chatbot.png" alt="ConnectJob 자연어 질의 챗봇 UI" width="860">
</p>

### 챗봇의 역할

| 사용자 입력 | 연결되는 기능 | 결과 |
|---|---|---|
| 기업 정보 질문 | BE2 기업 조회 및 Tavily 웹 검색 | 내부 기업정보 또는 출처가 포함된 웹 검색 결과 |
| 관심 직무 질문 | 채용공고 RAG 에이전트 | 직무에 맞는 채용공고 추천 |
| 보유 기술 기반 질문 | 채용공고 RAG + 추천 근거 | 기술·역량과 공고 요구사항 비교 |
| 기업과 공고를 함께 묻는 질문 | 기업정보 조회 + 채용공고 RAG | 기업정보와 프로젝트 공고 검색 결과를 한 응답에 제공 |

예시 질문은 다음과 같습니다.

```text
모아테크 회사 정보 알려줘
Python을 배웠는데 어떤 공고가 맞을까?
서울 지역 신입 데이터 분석 공고 중 SQL을 요구하는 공고를 추천해줘.
```

챗봇은 답변을 생성하는 화면에 그치지 않고, `trace_id`, 출처, 추천 근거, 경고 정보를 포함한 공통 JSON 결과를 사용자 응답으로 변환하는 서비스의 단일 진입점입니다.

<br>

## 채용공고 데이터와 BE3 검색

BE3는 P4-01의 기업 데이터를 바탕으로 P4-06이 준비한 공고를 검색합니다. Supabase에 공고 원본과 검색용 벡터를 저장하고, 검색 시 공고 ID로 두 데이터를 연결합니다.

| 단계 | 데이터 | 처리 내용 |
|---|---|---|
| P4-01 | `companies` | 금융위원회 기업 기본정보를 수집·정규화하고 최신값을 저장 |
| P4-06 | `search_jobs` | 기업별 교육용 공고를 생성하고 직무·기술·모집 기간 등 공고 정보를 저장 |
| 공고 임베딩 | `job_chunks` | 공고 텍스트를 청크로 나누어 임베딩하고 Supabase에 저장 |
| BE3 검색 | `job_chunks` + `search_jobs` | 벡터 유사도와 직무·경력·지역 등 메타데이터 조건을 적용해 공고를 검색 |

BE3는 사용자의 직무, 경력, 지역, 기술 질문을 검색 조건으로 변환하고, 벡터 유사도와 구조화 필터를 함께 적용해 추천 공고와 추천 근거를 반환합니다.

### P4-01 기업 기본정보 초기 적재

![P4-01 금융위원회 기업개요 조회, 응답 검증, 중복 제거 및 companies 저장 노드](README/p4-1.png)

수집 페이지를 설정하고 금융위원회 기업개요 API의 응답을 검증합니다. 기업정보를 정규화하고 중복을 제거한 뒤 `companies`에 최신값을 저장합니다. P4-03 기업 조회와 P4-06 공고 생성에서 이 데이터를 사용합니다.

### P4-02 기업재무정보 수집 구성

![P4-02 수집 대상 기업 조회, 연도별 요청 생성, 요약재무제표 API 호출 및 정규화 노드](README/p4-2.png)

대상 기업을 조회하고 기업별·연도별 요청을 만든 뒤, 금융위원회 요약재무제표 API를 호출해 응답을 정규화하는 흐름을 구성했습니다. 이 화면은 재무 수집 노드 구성 기록입니다. 첫 번째 시연 영상의 기업 설명은 Tavily가 찾은 공개 웹 자료를 바탕으로 제공합니다.

### P4-06 교육용 채용공고 생성

![P4-06 생성 기준 설정, 기업 후보 조회, 공고·기술스택·기간 생성 및 search_jobs 저장 노드](README/p4-6.png)

생성 기준을 설정하고 `companies`에서 대상 기업을 조회합니다. 기업별 교육용 공고에 직무, 요구 기술, 모집 기간을 채운 뒤 `search_jobs`에 저장하고 생성 결과를 요약합니다. BE3는 이 공고를 청킹·임베딩해 벡터 검색에 사용합니다.

<br>

## 서비스 동작 방식

```mermaid
flowchart TB
    A[1. 자연어 질문 입력] --> B[2. 질의 오케스트레이터]
    B --> C{3. 질문 유형 분류}
    C -->|기업 기본정보·뉴스 및 지도 링크| E[BE2 기업정보 조회]
    C -->|공개 기업정보·뉴스 검색| D[Tavily 웹 검색]
    C -->|채용공고 검색·추천| F[BE3 채용공고 RAG]
    E -->|필요한 기업정보를 확인하기 어려운 경우| D
    D --> H[4. 결과 통합 및 근거 정리]
    E --> H
    F --> H
    H --> I[5. 최종 응답]
```

| 단계 | 담당 구성 | 처리 내용 |
|---|---|---|
| 1. 질문 입력 | n8n Hosted Chat | 사용자의 자연어 질문 수신 |
| 2. 질문 해석 | 질의 오케스트레이터 | 질문 정규화, `trace_id` 생성, 의도 분류 |
| 3. 전문 처리 | BE2·Tavily·BE3 | 기업정보 조회, 공개 웹 검색, 프로젝트 공고 검색을 질문에 따라 호출 |
| 4. 결과 통합 | 질의 오케스트레이터 | 결과, 출처, 경고, 추천 근거 통합 |
| 5. 응답 | n8n Hosted Chat | 사용자가 이해할 수 있는 형태로 최종 결과 전달 |

<br>

## 워크플로우 구성

### BE1 질의 오케스트레이터

![BE1 채팅 입력, 의도 분류, 도구 호출 및 응답 통합 워크플로우](README/BE1.png)

`Hosted Chat 입력` → `입력 정규화·trace_id 생성` → `AI Agent 의도 분류` → `Tool 호출` → `결과 통합` → `최종 응답`

| 구성 | 역할 |
|---|---|
| `Chat Trigger` | 사용자 질문 수신 |
| `AI Agent` | 의도 분류 및 Tool 선택 |
| `Tavily Search` | 공개 기업정보·최근 뉴스 검색과 출처 제공 |
| `Company Agent Tool` | BE2 기업정보 조회 워크플로우 호출 |
| `Job RAG Tool` | 채용공고 RAG 에이전트 호출 |
| `Simple Memory` | 세션 대화 기억 |
| 결과 통합 | 각 도구의 조회 결과와 안내 문구를 채팅 응답으로 구성 |

### BE2 기업정보 조회

![BE2 기업 기본정보, 뉴스·지도 링크, 지원 범위 안내 분기](README/BE2.png)

BE2는 요청을 정규화한 뒤 기업 기본정보 조회, 뉴스·지도 링크, 지원 범위 안내로 분기하고 결과를 공통 응답으로 반환합니다. 등록된 기업의 기본정보는 Supabase에서 조회합니다.

#### P4-03 기업 기본정보 조회

![P4-03 조회 조건 정규화, companies 조회, 기업정보 응답 노드](README/p4-3.png)

P4-01이 저장한 `public.companies`에서 기업 ID, 법인등록번호 또는 기업명으로 기본정보를 조회합니다. 요청 시에는 저장된 기업 데이터를 사용합니다.

#### P4-04 뉴스·지도 검색 링크

![P4-04 입력 설정, 검색어 구성, 네이버 지도·뉴스 링크 생성 및 응답 노드](README/p4-4.png)

기업명과 주소를 바탕으로 네이버 뉴스·지도 검색 링크를 만듭니다. Tavily는 BE1에서 공개 웹 문서와 출처를 검색하는 별도 도구입니다.

### BE3 채용공고 RAG

![BE3 채용공고 적재·임베딩·벡터 검색 워크플로우](README/BE3.png)

| 세부 워크플로우 | 역할 |
|---|---|
| 채용공고 검색 에이전트 | 자연어 채용공고 검색·추천 |
| 채용공고 벡터화 | P4-06 생성 공고의 청킹·임베딩·벡터DB 적재 |
| 채용공고 검색 | Metadata 필터 + Vector Search |

적재 시에는 `search_jobs`에서 읽은 공고 텍스트의 임베딩을 `job_chunks`에 저장합니다. 검색 시에는 질문도 임베딩해 관련 청크를 찾고, 공고 ID별로 결과를 정리합니다.

- 모든 공고에 교육용 가상 데이터 여부 표시
- `job_id`와 `content_hash` 기반 중복 방지
- 직무·경력·지역·고용형태·모집 상태 필터
- 추천 근거와 유사도 반환, 출처 링크가 있는 경우 함께 제공

<br>

## 발표 시연 흐름

README에서 P4-01 기업정보 적재, P4-02 재무 수집 구성, P4-06 교육용 공고 생성을 차례로 소개합니다. Supabase에서 기업과 공고 예시를 확인하고, BE1·BE2·BE3 화면으로 조회 흐름을 설명한 뒤 영상 두 편을 순서대로 재생합니다.

| 순서 | 시연 영상 | 화면에서 확인할 내용 |
|---|---|---|
| 1 | Tavily 기업정보 보완 + BE3 공고 조회 | 공식 재무 자료를 확인하지 못한 상황에서 공개 웹 출처로 기업정보를 보완하고, 프로젝트 공고는 BE3에서 찾아 같은 응답에 제시 |
| 2 | 아모레퍼시픽 기업정보 조회 + 공고 결과 없음 | 내부 DB에서 기업 기본정보를 반환하고, 프로젝트 데이터에서 해당 기업의 공고 검색 결과가 없음을 별도로 안내 |

첫 영상은 한 질문에 서로 다른 출처의 정보를 결합하는 사례입니다. 두 번째 영상은 기업 조회 성공과 공고 검색 결과 없음이 함께 표시되는 사례입니다.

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
| UI | n8n Hosted Chat | 자연어 질의와 채용공고 검색·추천 결과 표시 |
| AI Orchestration | AI Agent · Simple Memory | 의도 분류, Tool 선택, 세션 문맥 유지 |
| Web Search | Tavily Search | 공개 기업정보와 최근 뉴스 검색 |
| Database | Supabase PostgreSQL | P4-01 기업정보와 P4-06 교육용 공고 데이터 저장 |
| Vector Search | Supabase pgvector | 공고 청크 임베딩 저장 및 유사도 검색 |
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
├── README/                              # BE1·BE2·BE3 및 P4-01~P4-04·P4-06 화면
├── docs/
│   ├── images/connectjob-overview.svg   # README 서비스 구조 애니메이션
│   ├── images/connectjob-chatbot.png    # 챗봇 UI 화면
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

