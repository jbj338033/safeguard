"""데이터 수집 오케스트레이터.

사용법:
    python -m app.data.ingest [command]

commands:
    micro    - 마이크로데이터 CSV를 DuckDB에 적재
    laws     - 안전보건법령을 수집하고 임베딩 생성
    cases    - 재해사례 수집
    jobs     - 워크넷 직업정보 수집
    all      - 전체 수집
"""

import asyncio
import json
import logging
import sys
from pathlib import Path

from app.config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


async def ingest_micro() -> None:
    from app.data.duckdb_loader import load_all_micro_csvs

    data_dir = Path(settings.data_dir)
    if not any(data_dir.glob("micro_*.csv")):
        logger.error(
            "no micro CSV files found in %s. "
            "download from data.go.kr (dataset 15127634) and save as micro_YYYY.csv",
            data_dir,
        )
        return

    total = load_all_micro_csvs()
    logger.info("micro ingestion complete: %d records", total)


async def ingest_laws() -> None:
    from app.data.embeddings import init_vector_table, store_law_embeddings
    from app.data.sources.kosha import fetch_all_laws
    from app.db import async_session

    logger.info("fetching laws from KOSHA API...")
    laws = await fetch_all_laws()
    logger.info("fetched %d unique law documents", len(laws))

    # 원본 JSON 저장 (백업)
    out_dir = Path(settings.data_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "laws.json", "w", encoding="utf-8") as f:
        json.dump([{"doc_id": l.doc_id, "category": l.category, "title": l.title, "content": l.content} for l in laws], f, ensure_ascii=False, indent=2)

    logger.info("generating embeddings and storing to pgvector...")
    async with async_session() as session:
        await init_vector_table(session)
        stored = await store_law_embeddings(laws, session)
    logger.info("laws ingestion complete: %d embeddings stored", stored)


async def ingest_cases() -> None:
    from app.data.sources.kosha import fetch_accident_cases

    businesses = ["제조업", "건설업", "서비스업", "운수업"]
    all_cases = []

    for biz in businesses:
        for page in range(1, 11):  # 최대 10페이지
            cases = await fetch_accident_cases(business=biz, page=page, size=100)
            if not cases:
                break
            all_cases.extend(cases)
            logger.info("fetched %d cases for %s page %d", len(cases), biz, page)

    # JSON 저장
    out_dir = Path(settings.data_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "accident_cases.json", "w", encoding="utf-8") as f:
        json.dump(
            [{"board_no": c.board_no, "title": c.title, "business": c.business, "content": c.content} for c in all_cases],
            f, ensure_ascii=False, indent=2,
        )

    logger.info("cases ingestion complete: %d cases", len(all_cases))


async def ingest_jobs() -> None:
    from app.data.sources.worknet import fetch_all_jobs

    logger.info("fetching job details from WorkNet...")
    jobs = await fetch_all_jobs()

    out_dir = Path(settings.data_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "jobs.json", "w", encoding="utf-8") as f:
        json.dump(
            [
                {
                    "code": j.code,
                    "name": j.name,
                    "summary": j.summary,
                    "environments": j.environments,
                    "salary_info": j.salary_info,
                    "prospect": j.prospect,
                }
                for j in jobs
            ],
            f, ensure_ascii=False, indent=2,
        )

    logger.info("jobs ingestion complete: %d jobs", len(jobs))


async def ingest_all() -> None:
    await ingest_micro()
    await ingest_cases()
    await ingest_jobs()
    await ingest_laws()  # 마지막 (임베딩 비용 발생)


def main() -> None:
    command = sys.argv[1] if len(sys.argv) > 1 else "all"

    commands = {
        "micro": ingest_micro,
        "laws": ingest_laws,
        "cases": ingest_cases,
        "jobs": ingest_jobs,
        "all": ingest_all,
    }

    if command not in commands:
        print(f"unknown command: {command}")
        print(f"available: {', '.join(commands)}")
        sys.exit(1)

    asyncio.run(commands[command]())


if __name__ == "__main__":
    main()
