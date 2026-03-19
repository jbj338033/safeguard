"""RAG 파이프라인: 법령 검색 + LLM 생성."""

import logging

from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.data.embeddings import search_similar

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """당신은 산업안전보건법과 중대재해처벌법 전문 법령 정보 안내 시스템입니다.

규칙:
- 제공된 법령 자료만을 근거로 답변하세요
- 답변 시 관련 법 조문을 반드시 인용하세요 (예: "산업안전보건법 제36조에 따르면...")
- 확실하지 않은 내용은 "관련 법령을 확인하지 못했습니다"라고 답하세요
- "~해야 합니다"(지시) 대신 "~로 규정되어 있습니다"(사실 전달) 톤을 사용하세요
- 모든 답변은 법률 자문이 아닌 법령 정보 안내입니다

사용자 사업장 정보가 제공되면 해당 조건에 맞는 법규를 안내하세요."""

DISCLAIMER = (
    "본 내용은 법률 자문이 아닌 법령 정보 안내이며, "
    "구체적 사안에 대해서는 변호사 또는 공인노무사와 상담하시기 바랍니다."
)


async def generate_answer(
    question: str,
    session: AsyncSession,
    industry_code: str | None = None,
    worker_count: int | None = None,
    region: str | None = None,
) -> dict:
    # 1. 벡터 검색으로 관련 법령 retrieval
    context_docs = await search_similar(question, session, limit=5)

    # 2. 컨텍스트 구성
    context_parts = []
    sources = []
    for doc in context_docs:
        context_parts.append(f"[{doc['title']}]\n{doc['content']}")
        sources.append({
            "law_name": doc["title"],
            "article": doc["doc_id"],
            "url": "",
        })

    context = "\n\n---\n\n".join(context_parts)

    # 3. 사업장 정보 추가
    workplace_info = ""
    if any([industry_code, worker_count, region]):
        parts = []
        if industry_code:
            parts.append(f"업종: {industry_code}")
        if worker_count:
            parts.append(f"근로자 수: {worker_count}인")
        if region:
            parts.append(f"지역: {region}")
        workplace_info = f"\n\n사용자 사업장 정보: {', '.join(parts)}"

    # 4. LLM 생성
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    response = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"관련 법령 자료:\n{context}{workplace_info}\n\n질문: {question}",
            },
        ],
        temperature=0.3,
        max_completion_tokens=1000,
    )

    answer = response.choices[0].message.content or ""

    return {
        "answer": answer,
        "sources": sources,
        "disclaimer": DISCLAIMER,
    }
