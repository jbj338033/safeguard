from fastapi import APIRouter, Query

router = APIRouter()


@router.get("")
async def get_feed(
    industry_code: str = Query(...),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    # TODO: implement
    raise NotImplementedError
