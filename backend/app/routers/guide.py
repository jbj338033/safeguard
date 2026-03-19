from fastapi import APIRouter, Query

router = APIRouter()


@router.get("/checklist")
async def get_checklist(
    industry_code: str = Query(...),
    worker_count: int = Query(...),
):
    # TODO: implement
    raise NotImplementedError
