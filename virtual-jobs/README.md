# ConnectJob Virtual Jobs

Supabase `public.search_jobs`의 교육용 가상 채용공고를 조회하는 Streamlit 화면입니다.

## 구성

```text
virtual-jobs/
├─ frontend/
│  └─ app.py                 # Streamlit 화면
├─ backend/
│  ├─ __init__.py
│  └─ repository.py          # Supabase PostgreSQL 조회
├─ .env.example
├─ requirements.txt
└─ README.md
```

별도의 백엔드 서버는 두지 않았습니다. 현재 규모에서는 Streamlit이 `backend/repository.py`를 호출해 Supabase PostgreSQL을 직접 읽는 구조가 간단하고 충분합니다.

## 실행

PowerShell에서 `virtual-jobs` 폴더로 이동한 뒤:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run frontend/app.py
```

`.env`에는 실제 Supabase DB 연결값을 입력합니다. `.env`는 Git에 커밋하지 않습니다.

브라우저에서 `http://localhost:8501`을 엽니다.

## 현재 화면 기능

- 직무 드롭다운
- 지역 드롭다운
- 기업명·공고명·본문 검색
- 필수/우대 기술 멀티셀렉트
- 모집 중인 공고만 표시
- 공고 카드와 상세보기
- 가상공고 안내 표시

현재 `source_url`은 공고 HTML 서버가 연결되기 전까지 데이터 확인용 링크입니다. BE3의 HTML 수집·임베딩 파이프라인은 이 화면과 분리되어 `search_jobs` 원본과 공고 HTML을 사용합니다.
