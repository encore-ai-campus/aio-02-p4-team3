from __future__ import annotations

import html
import math
import os
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.repository import count_matching_jobs, count_open_jobs, get_filter_options, search_jobs  # noqa: E402


st.set_page_config(
    page_title="ConnectJob | 가상 채용공고",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed",
)


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap');

    :root {
      --navy: #15253f;
      --blue: #2e6de6;
      --blue-soft: #edf4ff;
      --ink: #1d2939;
      --muted: #667085;
      --line: #e7ebf2;
      --bg: #f7f9fc;
      --green: #16845b;
    }
    .stApp { background: var(--bg); color: var(--ink); font-family: 'Inter', 'Noto Sans KR', sans-serif; }
    .block-container { max-width: 1240px; padding-top: 0.8rem; }
    header[data-testid="stHeader"] { background: transparent; }
    .brand { display:flex; align-items:center; gap:10px; color:var(--navy); font-size:1.35rem; font-weight:800; letter-spacing:-0.04em; }
    .brand-mark { width:32px; height:32px; display:grid; place-items:center; border-radius:10px; color:white; background:linear-gradient(135deg,#3478f6,#6ba5ff); box-shadow:0 8px 18px rgba(46,109,230,.22); }
    .topbar { display:flex; justify-content:space-between; align-items:center; padding:13px 0 15px; border-bottom:1px solid var(--line); }
    .nav-links { display:flex; gap:24px; color:#667085; font-size:.86rem; font-weight:600; }
    .nav-links span:first-child { color:var(--blue); }
    .hero { margin-top:22px; padding:38px 42px 34px; border-radius:22px; background:linear-gradient(118deg,#15253f 0%,#203b67 58%,#2c5eaa 100%); color:white; box-shadow:0 16px 35px rgba(21,37,63,.18); }
    .hero-kicker { color:#a9c8ff; font-size:.8rem; font-weight:700; letter-spacing:.08em; }
    .hero h1 { margin:9px 0 8px; font-size:2rem; letter-spacing:-.055em; }
    .hero p { margin:0; color:#d7e5ff; font-size:.95rem; }
    .search-panel { background:white; border:1px solid var(--line); border-radius:16px; padding:18px 20px 8px; margin-top:20px; box-shadow:0 8px 25px rgba(27,46,82,.05); }
    .section-title { margin:28px 0 12px; font-size:1.02rem; font-weight:800; color:var(--ink); letter-spacing:-.03em; }
    .metric { background:white; border:1px solid var(--line); border-radius:14px; padding:17px 19px; }
    .metric-label { color:var(--muted); font-size:.78rem; }
    .metric-value { margin-top:5px; font-size:1.35rem; font-weight:800; color:var(--navy); }
    .job-card { background:white; border:1px solid var(--line); border-radius:16px; padding:19px 21px; margin-bottom:12px; transition:box-shadow .2s, transform .2s; }
    .job-card:hover { box-shadow:0 10px 24px rgba(27,46,82,.08); transform:translateY(-1px); }
    .job-company { color:var(--muted); font-size:.83rem; font-weight:600; }
    .job-title { color:var(--navy); font-size:1.08rem; font-weight:800; margin:6px 0 12px; letter-spacing:-.035em; }
    .tag { display:inline-block; padding:5px 9px; border-radius:999px; background:#f1f5fb; color:#4a5b73; font-size:.72rem; margin:3px 4px 0 0; }
    .tag-blue { background:var(--blue-soft); color:#2b61c5; }
    .tag-green { background:#ecf9f2; color:var(--green); }
    .job-meta { color:#667085; font-size:.78rem; line-height:1.8; }
    .job-summary { color:#475467; font-size:.85rem; line-height:1.65; margin:12px 0 8px; }
    .empty { text-align:center; padding:54px 20px; border:1px dashed #cdd6e4; border-radius:16px; color:var(--muted); background:white; }
    .footer-note { color:#98a2b3; font-size:.76rem; margin-top:30px; padding:18px 0 30px; border-top:1px solid var(--line); }
    div[data-testid="stTextInput"] input, div[data-testid="stSelectbox"] div, div[data-testid="stMultiSelect"] div { border-radius:10px; }
    button[kind="primary"] { border-radius:10px; background:var(--blue); border:0; font-weight:700; }
    </style>
    """,
    unsafe_allow_html=True,
)


def format_date(value: object) -> str:
    if not value:
        return "기간 미정"
    if isinstance(value, datetime):
        return value.strftime("%Y.%m.%d")
    return str(value)[:10].replace("-", ".")


def esc(value: object) -> str:
    return html.escape(str(value or ""))


def tags(values: list[str], kind: str = "") -> str:
    class_name = f"tag {kind}".strip()
    return "".join(f'<span class="{class_name}">{esc(value)}</span>' for value in values)


st.markdown(
    """
    <div class="topbar">
      <div class="brand"><div class="brand-mark">C</div> CONNECTJOB</div>
      <div class="nav-links"><span>채용공고</span><span>기업분석</span><span>추천공고</span><span>서비스 안내</span></div>
    </div>
    <section class="hero">
      <div class="hero-kicker">EDUCATIONAL JOB DISCOVERY</div>
      <h1>나에게 맞는 채용공고를 찾아보세요</h1>
      <p>직무와 지역을 선택하면 현재 모집 중인 교육용 가상공고를 한눈에 확인할 수 있습니다.</p>
    </section>
    """,
    unsafe_allow_html=True,
)


try:
    options = get_filter_options()
    open_count = count_open_jobs()
    db_error = None
except Exception as error:  # noqa: BLE001
    options = {"categories": [], "regions": [], "skills": []}
    open_count = 0
    db_error = str(error)


with st.container():
    st.markdown('<div class="search-panel">', unsafe_allow_html=True)
    first_row = st.columns([1.25, 1.0, 1.0, 1.35])
    with first_row[0]:
        keyword = st.text_input("검색어", placeholder="기업명, 공고명, 기술을 검색하세요")
    with first_row[1]:
        category = st.selectbox("직무", ["전체 직무", *options["categories"]])
    with first_row[2]:
        region = st.selectbox("지역", ["전체 지역", *options["regions"]])
    with first_row[3]:
        skill_filter = st.multiselect("기술·역량", options["skills"], placeholder="필수·우대 기술 선택")
    st.markdown('</div>', unsafe_allow_html=True)


if db_error:
    st.error("Supabase DB에 연결하지 못했습니다. virtual-jobs/.env의 DB 연결값을 확인하세요.")
    with st.expander("오류 상세"):
        st.code(db_error)
    st.stop()


selected_category = None if category == "전체 직무" else category
selected_region = None if region == "전체 지역" else region
filter_key = (keyword.strip(), selected_category, selected_region, tuple(skill_filter))
if st.session_state.get("job_filter_key") != filter_key:
    st.session_state.job_filter_key = filter_key
    st.session_state.job_page = 1

page_size = 20
try:
    total_count = count_matching_jobs(
        category=selected_category,
        region=selected_region,
        keyword=keyword.strip(),
        skills=skill_filter,
    )
    total_pages = max(1, math.ceil(total_count / page_size))
    current_page = min(max(1, int(st.session_state.get("job_page", 1))), total_pages)
    st.session_state.job_page = current_page
    jobs = search_jobs(
        category=selected_category,
        region=selected_region,
        keyword=keyword.strip(),
        skills=skill_filter,
        limit=page_size,
        offset=(current_page - 1) * page_size,
    )
except Exception as error:  # noqa: BLE001
    st.error("공고를 조회하지 못했습니다. search_jobs 테이블과 DB 권한을 확인하세요.")
    with st.expander("오류 상세"):
        st.code(str(error))
    st.stop()


metric_cols = st.columns(3)
with metric_cols[0]:
    st.markdown(f'<div class="metric"><div class="metric-label">현재 모집 중인 공고</div><div class="metric-value">{open_count:,}건</div></div>', unsafe_allow_html=True)
with metric_cols[1]:
    st.markdown(f'<div class="metric"><div class="metric-label">검색 결과</div><div class="metric-value">{total_count:,}건</div></div>', unsafe_allow_html=True)
with metric_cols[2]:
    selected_label = category if category != "전체 직무" else "전체 직무"
    st.markdown(f'<div class="metric"><div class="metric-label">선택한 직무</div><div class="metric-value">{esc(selected_label)}</div></div>', unsafe_allow_html=True)


st.markdown(f'<div class="section-title">추천 채용공고 <span style="color:#98a2b3;font-weight:500;font-size:.82rem">최신 게시순 · {current_page}/{total_pages}페이지</span></div>', unsafe_allow_html=True)

if total_count > 0:
    page_cols = st.columns([1, 2, 1])
    with page_cols[0]:
        if st.button("← 이전", disabled=current_page <= 1, use_container_width=True, key="jobs-prev"):
            st.session_state.job_page = current_page - 1
            st.rerun()
    with page_cols[1]:
        st.markdown(f'<div style="text-align:center;color:#667085;padding:8px 0;font-size:.84rem">{total_count:,}개 공고 중 {(current_page - 1) * page_size + 1:,}–{min(current_page * page_size, total_count):,}</div>', unsafe_allow_html=True)
    with page_cols[2]:
        if st.button("다음 →", disabled=current_page >= total_pages, use_container_width=True, key="jobs-next"):
            st.session_state.job_page = current_page + 1
            st.rerun()

if not jobs:
    st.markdown('<div class="empty"><div style="font-size:2rem">🔎</div><h3>조건에 맞는 공고가 없습니다</h3><p>직무나 지역 조건을 조금 넓혀 다시 검색해보세요.</p></div>', unsafe_allow_html=True)
else:
    for job in jobs:
        required = job.get("required_skills") or []
        preferred = job.get("preferred_skills") or []
        benefits = job.get("benefits") or []
        card = f"""
        <div class="job-card">
          <div class="job-company">{esc(job.get('company_name'))}</div>
          <div class="job-title">{esc(job.get('title'))}</div>
          <div class="job-meta">📍 {esc(job.get('region_group') or job.get('region'))} &nbsp;·&nbsp; {esc(job.get('employment_type'))} &nbsp;·&nbsp; {esc(job.get('experience_type'))}</div>
          <div style="margin-top:8px">{tags([str(job.get('job_category') or '')], 'tag-blue')}{tags(required, '')}</div>
          <div class="job-summary">{esc((job.get('body') or '')[:180])}{'…' if len(job.get('body') or '') > 180 else ''}</div>
          <div class="job-meta">모집기간 {format_date(job.get('posted_at'))} ~ {format_date(job.get('closes_at'))} &nbsp;·&nbsp; 모집인원 {esc(job.get('headcount'))}명</div>
        </div>
        """
        st.markdown(card, unsafe_allow_html=True)
        with st.expander("공고 상세 보기", expanded=False):
            st.markdown(f"### {job.get('title')}")
            st.caption(f"{job.get('company_name')} · {job.get('region')} · {job.get('employment_type')}")
            st.markdown("**필수 기술·역량**")
            st.markdown(tags(required, "tag-blue") or "등록된 필수 기술이 없습니다.", unsafe_allow_html=True)
            st.markdown("**우대 기술·역량**")
            st.markdown(tags(preferred, "tag-green") or "등록된 우대 기술이 없습니다.", unsafe_allow_html=True)
            st.markdown("**복지·우대사항**")
            st.markdown(tags(benefits, "") or "등록된 복지 정보가 없습니다.", unsafe_allow_html=True)
            st.markdown("**공고 내용**")
            st.write(job.get("body") or "내용이 없습니다.")
            if job.get("source_url"):
                st.link_button("공고 원문 열기", job["source_url"], use_container_width=False)


st.markdown(
    '<div class="footer-note">본 서비스의 채용공고는 ConnectJob 시연을 위한 교육용 가상 데이터입니다. 실제 채용 여부와 무관합니다.</div>',
    unsafe_allow_html=True,
)
