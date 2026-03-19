import json
from pathlib import Path

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.config import settings

router = APIRouter()


class FeedItem(BaseModel):
    id: str
    date: str
    title: str
    summary: str
    checkpoints: list[str]


class FeedResponse(BaseModel):
    items: list[FeedItem]
    total: int


# 업종 코드 → 재해사례 업종명
INDUSTRY_MAP = {
    "C": "제조업",
    "F": "건설업",
    "G": "서비스업",
    "H": "운수업",
    "I": "서비스업",
}


@router.get("", response_model=FeedResponse)
async def get_feed(
    industry_code: str = Query(...),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    # 수집된 재해사례 JSON에서 업종 필터링
    cases_path = Path(settings.data_dir) / "accident_cases.json"
    if not cases_path.exists():
        return FeedResponse(items=[], total=0)

    with open(cases_path, encoding="utf-8") as f:
        all_cases = json.load(f)

    target_biz = INDUSTRY_MAP.get(industry_code, "")
    filtered = [c for c in all_cases if target_biz in c.get("business", "")]

    total = len(filtered)
    start = (page - 1) * size
    page_items = filtered[start : start + size]

    items = [
        FeedItem(
            id=c["board_no"],
            date="",
            title=c["title"],
            summary=c["content"][:200] if c["content"] else "",
            checkpoints=[],  # TODO: NLP로 체크포인트 자동 생성
        )
        for c in page_items
    ]

    return FeedResponse(items=items, total=total)
