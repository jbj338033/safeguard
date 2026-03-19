"""안전보건공단 API 클라이언트.

- 재해사례 조회: /B552468/disaster_attach_api/Disaster_attach_api
- 법령 스마트검색: /B552468/srch/smartSearch
"""

import logging
from dataclasses import dataclass

from app.data.sources.base import data_go_kr_client

logger = logging.getLogger(__name__)


# -- 법령 스마트검색 ----------------------------------------------------------


CATEGORY_ALL = "0"
CATEGORY_OSH_ACT = "1"  # 산업안전보건법
CATEGORY_OSH_DECREE = "2"  # 시행령
CATEGORY_OSH_RULE = "3"  # 시행규칙
CATEGORY_OSH_STANDARDS = "4"  # 기준에 관한 규칙
CATEGORY_NOTICE = "5"  # 고시/훈령/예규
CATEGORY_KOSHA_GUIDE = "7"  # KOSHA GUIDE
CATEGORY_SADA_ACT = "8"  # 중대재해처벌법
CATEGORY_SADA_DECREE = "9"  # 중대재해처벌법 시행령

LAW_CATEGORIES = [
    CATEGORY_OSH_ACT,
    CATEGORY_OSH_DECREE,
    CATEGORY_OSH_RULE,
    CATEGORY_OSH_STANDARDS,
    CATEGORY_NOTICE,
    CATEGORY_KOSHA_GUIDE,
    CATEGORY_SADA_ACT,
    CATEGORY_SADA_DECREE,
]


@dataclass
class LawSearchResult:
    doc_id: str
    category: str
    title: str
    content: str
    score: float


async def search_law(keyword: str, category: str = CATEGORY_ALL, page: int = 1, size: int = 10) -> list[LawSearchResult]:
    async with data_go_kr_client() as client:
        resp = await client.get(
            "/B552468/srch/smartSearch",
            params={
                "searchValue": keyword,
                "category": category,
                "pageNo": str(page),
                "numOfRows": str(size),
            },
        )
        resp.raise_for_status()
        data = resp.json()

    body = data.get("response", {}).get("body", {})
    items = body.get("items", {})
    if isinstance(items, dict):
        items = items.get("item", [])
    if isinstance(items, dict):
        items = [items]
    if not isinstance(items, list):
        items = []

    results = []
    for item in items:
        results.append(
            LawSearchResult(
                doc_id=str(item.get("doc_id", "")),
                category=str(item.get("category", "")),
                title=str(item.get("title", "")),
                content=str(item.get("content", "")),
                score=float(item.get("score", 0)),
            )
        )
    return results


async def fetch_all_laws(categories: list[str] | None = None, page_size: int = 100) -> list[LawSearchResult]:
    """모든 카테고리의 법령 데이터를 수집 (임베딩용)."""
    categories = categories or LAW_CATEGORIES
    all_results: list[LawSearchResult] = []

    # 주요 산업안전 키워드로 검색하여 법령 수집
    keywords = [
        "안전", "보건", "위험", "재해", "사고", "보호구", "점검",
        "관리자", "위험성평가", "작업중지", "안전교육", "유해물질",
    ]

    for cat in categories:
        for kw in keywords:
            try:
                results = await search_law(kw, category=cat, size=page_size)
                all_results.extend(results)
                logger.info("fetched %d results for category=%s keyword=%s", len(results), cat, kw)
            except Exception:
                logger.exception("failed to fetch category=%s keyword=%s", cat, kw)

    # doc_id 기준 중복 제거
    seen = set()
    unique = []
    for r in all_results:
        if r.doc_id not in seen:
            seen.add(r.doc_id)
            unique.append(r)

    logger.info("total unique law documents: %d", len(unique))
    return unique


# -- 재해사례 조회 -----------------------------------------------------------


@dataclass
class AccidentCase:
    board_no: str
    title: str
    business: str
    content: str


async def fetch_accident_cases(
    business: str = "",
    keyword: str = "",
    page: int = 1,
    size: int = 10,
) -> list[AccidentCase]:
    async with data_go_kr_client() as client:
        params: dict[str, str] = {
            "pageNo": str(page),
            "numOfRows": str(size),
        }
        if business:
            params["business"] = business
        if keyword:
            params["keyword"] = keyword

        resp = await client.get(
            "/B552468/disaster_attach_api/Disaster_attach_api",
            params=params,
        )
        resp.raise_for_status()
        data = resp.json()

    items = data.get("items") or data.get("body", {}).get("items") or []
    if isinstance(items, dict):
        items = items.get("item", [])
    if isinstance(items, dict):
        items = [items]

    return [
        AccidentCase(
            board_no=str(item.get("boardno", "")),
            title=str(item.get("title", "")),
            business=str(item.get("business", "")),
            content=str(item.get("content", "")),
        )
        for item in items
    ]
