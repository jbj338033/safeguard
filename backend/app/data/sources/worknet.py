"""워크넷 직업정보 API 클라이언트.

목록 조회: work24.go.kr/cm/openApi/call/wk/callOpenApiSvcInfo212L01.do
상세 조회: work24.go.kr/cm/openApi/call/wk/callOpenApiSvcInfo212D01.do

주의: data.go.kr 인증키가 아닌 워크넷 자체 인증키 필요 (openapi.work.go.kr)
"""

import logging
from dataclasses import dataclass, field
from xml.etree import ElementTree

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

BASE = "https://www.work24.go.kr/cm/openApi/call/wk"


@dataclass
class JobInfo:
    code: str
    name: str
    category_code: str
    category_name: str


@dataclass
class JobDetail:
    code: str
    name: str
    summary: str
    environments: list[dict[str, str]] = field(default_factory=list)
    salary_info: str = ""
    prospect: str = ""


async def fetch_job_list(keyword: str = "", page: int = 1, size: int = 100) -> list[JobInfo]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        params: dict[str, str] = {
            "authKey": settings.worknet_api_key,
            "returnType": "XML",
            "target": "JOBCD",
            "startPage": str(page),
            "display": str(size),
        }
        if keyword:
            params["srchType"] = "K"
            params["keyword"] = keyword

        resp = await client.get(f"{BASE}/callOpenApiSvcInfo212L01.do", params=params)
        resp.raise_for_status()

    root = ElementTree.fromstring(resp.text)
    jobs: list[JobInfo] = []

    for item in root.iter("item"):
        jobs.append(
            JobInfo(
                code=_text(item, "jobCd"),
                name=_text(item, "jobNm"),
                category_code=_text(item, "jobClcd"),
                category_name=_text(item, "jobClcdNM"),
            )
        )

    return jobs


async def fetch_job_detail(job_code: str) -> JobDetail | None:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(
            f"{BASE}/callOpenApiSvcInfo212D01.do",
            params={
                "authKey": settings.worknet_api_key,
                "returnType": "XML",
                "target": "JOBCD",
                "jobCd": job_code,
            },
        )
        resp.raise_for_status()

    root = ElementTree.fromstring(resp.text)
    item = root.find(".//item")
    if item is None:
        return None

    environments: list[dict[str, str]] = []
    for env in root.iter("environment"):
        environments.append({
            "name": env.text or "",
        })
    # performList 하위에 작업환경 정보가 있을 수 있음
    for perf in root.iter("perform"):
        env_name = _text(perf, "environment")
        if env_name:
            environments.append({
                "name": env_name,
                "importance": _text(perf, "importance"),
            })

    return JobDetail(
        code=_text(item, "jobCd"),
        name=_text(item, "jobNm"),
        summary=_text(item, "inform"),
        environments=environments,
        salary_info=_text(item, "salaryAvg"),
        prospect=_text(item, "prospect"),
    )


async def fetch_all_jobs() -> list[JobDetail]:
    """전체 직업 목록 조회 → 각 직업 상세 수집."""
    job_list = await fetch_job_list(size=1000)
    logger.info("fetched %d jobs from list", len(job_list))

    details: list[JobDetail] = []
    for job in job_list:
        try:
            detail = await fetch_job_detail(job.code)
            if detail:
                details.append(detail)
        except Exception:
            logger.exception("failed to fetch detail for %s", job.code)

    logger.info("fetched %d job details", len(details))
    return details


def _text(el: ElementTree.Element, tag: str) -> str:
    child = el.find(tag)
    return child.text.strip() if child is not None and child.text else ""
