from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    industry_code: str | None = None
    worker_count: int | None = None
    region: str | None = None


class Source(BaseModel):
    law_name: str
    article: str
    url: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    disclaimer: str


DISCLAIMER = (
    "본 내용은 법률 자문이 아닌 법령 정보 안내이며, "
    "구체적 사안에 대해서는 변호사 또는 공인노무사와 상담하시기 바랍니다."
)


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest):
    # TODO: implement RAG pipeline
    raise NotImplementedError
