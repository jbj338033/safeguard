"""근로복지공단 산재/고용보험 API 클라이언트.

엔드포인트: /B490001/gySjbPstateInfoService/getGySjBoheomBsshItem
"""

import logging
from dataclasses import dataclass

from app.data.sources.base import data_go_kr_client

logger = logging.getLogger(__name__)


@dataclass
class InsuredWorkplace:
    name: str
    address: str
    worker_count: int
    established_date: str
    business_number: str
    industry_name_sanjae: str
    industry_name_goyong: str
    insurance_type: str  # 1: 산재, 2: 고용


async def fetch_workplaces(
    insurance_type: str = "1",
    page: int = 1,
    size: int = 100,
    business_number: str = "",
) -> list[InsuredWorkplace]:
    async with data_go_kr_client() as client:
        params: dict[str, str] = {
            "pageNo": str(page),
            "numOfRows": str(size),
            "opaBoheomFg": insurance_type,
        }
        if business_number:
            params["v_saeopjaDrno"] = business_number

        resp = await client.get(
            "/B490001/gySjbPstateInfoService/getGySjBoheomBsshItem",
            params=params,
        )
        resp.raise_for_status()

    # XML 응답을 JSON으로 파싱 (httpx는 XML 자동 파싱 안 함)
    # 근로복지공단 API는 XML 반환이 기본
    text = resp.text
    logger.debug("comwel response: %s", text[:500])

    # TODO: XML 파싱 구현 (xmltodict 또는 ElementTree)
    # 임시로 빈 리스트 반환
    return []


async def fetch_all_workplaces(insurance_type: str = "1", max_pages: int = 100) -> list[InsuredWorkplace]:
    """산재보험 가입 사업장 전체 수집."""
    all_items: list[InsuredWorkplace] = []
    for page in range(1, max_pages + 1):
        items = await fetch_workplaces(insurance_type=insurance_type, page=page, size=1000)
        if not items:
            break
        all_items.extend(items)
        logger.info("fetched page %d, total: %d", page, len(all_items))
    return all_items
