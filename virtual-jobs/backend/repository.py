from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Any, Iterator

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row


load_dotenv()


@contextmanager
def get_connection() -> Iterator[psycopg.Connection[Any]]:
    """Open a short-lived read connection to Supabase PostgreSQL."""
    host = os.getenv("SUPABASE_DB_HOST", "").strip()
    if not host:
        raise RuntimeError("SUPABASE_DB_HOST가 설정되지 않았습니다. virtual-jobs/.env를 확인하세요.")

    connection = psycopg.connect(
        host=host,
        port=int(os.getenv("SUPABASE_DB_PORT", "5432")),
        dbname=os.getenv("SUPABASE_DB_NAME", "postgres"),
        user=os.getenv("SUPABASE_DB_USER", "postgres"),
        password=os.getenv("SUPABASE_DB_PASSWORD", ""),
        sslmode=os.getenv("SUPABASE_DB_SSLMODE", "require"),
        row_factory=dict_row,
        connect_timeout=10,
    )
    try:
        yield connection
    finally:
        connection.close()


REGION_ALIASES = {
    "서울시": "서울",
    "서울특별시": "서울",
    "부산시": "부산",
    "부산광역시": "부산",
    "대구시": "대구",
    "대구광역시": "대구",
    "인천시": "인천",
    "인천광역시": "인천",
    "광주시": "광주",
    "광주광역시": "광주",
    "대전시": "대전",
    "대전광역시": "대전",
    "울산시": "울산",
    "울산광역시": "울산",
    "세종특별자치시": "세종",
    "경기도": "경기",
    "강원특별자치도": "강원",
    "충청북도": "충북",
    "충청남도": "충남",
    "전라북도": "전북",
    "전북특별자치도": "전북",
    "전라남도": "전남",
    "경상북도": "경북",
    "경상남도": "경남",
    "제주특별자치도": "제주",
}


def _first_region(value: str | None) -> str:
    first = (value or "").strip().split(" ", 1)[0]
    return REGION_ALIASES.get(first, first)


def get_filter_options() -> dict[str, list[str]]:
    query = """
        select distinct job_category
        from public.search_jobs
        where is_synthetic = true
          and status = 'open'
          and (closes_at is null or closes_at >= now())
          and job_category is not null
        order by job_category;
    """
    region_query = """
        select distinct split_part(region, ' ', 1) as region_group
        from public.search_jobs
        where is_synthetic = true
          and status = 'open'
          and (closes_at is null or closes_at >= now())
          and region is not null
          and btrim(region) <> ''
        order by region_group;
    """
    skill_query = """
        select distinct skill
        from public.search_jobs,
             unnest(required_skills || preferred_skills) as skill
        where is_synthetic = true
          and status = 'open'
          and (closes_at is null or closes_at >= now())
        order by skill;
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            categories = [row["job_category"] for row in cursor.fetchall()]
            cursor.execute(region_query)
            regions = sorted({_first_region(row["region_group"]) for row in cursor.fetchall() if row["region_group"]})
            cursor.execute(skill_query)
            skills = [row["skill"] for row in cursor.fetchall() if row["skill"]]

    return {"categories": categories, "regions": regions, "skills": skills}


def count_open_jobs() -> int:
    query = """
        select count(*) as count
        from public.search_jobs
        where is_synthetic = true
          and status = 'open'
          and (closes_at is null or closes_at >= now());
    """
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return int(cursor.fetchone()["count"])


def _build_job_filters(
    *,
    category: str | None = None,
    region: str | None = None,
    keyword: str = "",
    skills: list[str] | None = None,
) -> tuple[list[str], list[Any]]:
    conditions = [
        "is_synthetic = true",
        "status = 'open'",
        "(closes_at is null or closes_at >= now())",
    ]
    params: list[Any] = []

    if category:
        conditions.append("job_category = %s")
        params.append(category)
    if region:
        conditions.append("region ilike %s")
        params.append(f"{region}%")
    if keyword:
        conditions.append("(company_name ilike %s or title ilike %s or body ilike %s)")
        keyword_value = f"%{keyword}%"
        params.extend([keyword_value, keyword_value, keyword_value])
    if skills:
        conditions.append("(required_skills || preferred_skills) && %s::text[]")
        params.append(skills)

    return conditions, params


def count_matching_jobs(
    *,
    category: str | None = None,
    region: str | None = None,
    keyword: str = "",
    skills: list[str] | None = None,
) -> int:
    conditions, params = _build_job_filters(
        category=category,
        region=region,
        keyword=keyword,
        skills=skills,
    )
    query = f"select count(*) as count from public.search_jobs where {' and '.join(conditions)};"
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, params)
            return int(cursor.fetchone()["count"])


def search_jobs(
    *,
    category: str | None = None,
    region: str | None = None,
    keyword: str = "",
    skills: list[str] | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[dict[str, Any]]:
    """Return one page of currently open synthetic jobs matching the filters."""
    conditions, params = _build_job_filters(
        category=category,
        region=region,
        keyword=keyword,
        skills=skills,
    )

    query = f"""
        select
          job_id, company_id, company_name, title, body, job_category,
          required_skills, preferred_skills, benefits, industry_code,
          region, experience_type, experience_min, employment_type,
          headcount, salary_text, posted_at, closes_at, source_url
        from public.search_jobs
        where {' and '.join(conditions)}
        order by posted_at desc, company_name asc, title asc
        limit %s offset %s;
    """
    params.extend([
        max(1, min(int(limit), 100)),
        max(0, int(offset)),
    ])

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()

    for row in rows:
        row["region_group"] = _first_region(row.get("region"))
        row["required_skills"] = row.get("required_skills") or []
        row["preferred_skills"] = row.get("preferred_skills") or []
        row["benefits"] = row.get("benefits") or []
    return rows
