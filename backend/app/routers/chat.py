from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.services.rag import generate_answer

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


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest, db: AsyncSession = Depends(get_db)):
    result = await generate_answer(
        question=req.message,
        session=db,
        industry_code=req.industry_code,
        worker_count=req.worker_count,
        region=req.region,
    )

    return ChatResponse(
        answer=result["answer"],
        sources=[Source(**s) for s in result["sources"]],
        disclaimer=result["disclaimer"],
    )
