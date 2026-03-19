"""DuckDB 초기화 및 마이크로데이터 적재.

산재 마이크로데이터(CSV)를 DuckDB에 로드하고 분석 쿼리를 제공한다.
CSV는 data.go.kr에서 수동 다운로드 후 data_dir에 배치.
"""

import logging
from pathlib import Path

import duckdb

from app.config import settings

logger = logging.getLogger(__name__)

_con: duckdb.DuckDBPyConnection | None = None


def get_connection() -> duckdb.DuckDBPyConnection:
    global _con
    if _con is None:
        Path(settings.duckdb_path).parent.mkdir(parents=True, exist_ok=True)
        _con = duckdb.connect(settings.duckdb_path)
        _init_schema(_con)
    return _con


def _init_schema(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        CREATE TABLE IF NOT EXISTS micro_accidents (
            year INTEGER,
            victim_type VARCHAR,      -- 재해자구분 (사고재해/업무상질병)
            industry_large VARCHAR,   -- 대업종
            industry_medium VARCHAR,  -- 중업종
            accident_type VARCHAR,    -- 발생형태
            company_size VARCHAR,     -- 규모
            gender VARCHAR,           -- 성별
            age_group VARCHAR,        -- 연령대
            tenure VARCHAR,           -- 근무기간
            severity VARCHAR,         -- 재해정도
            region VARCHAR,           -- 지역
            construction_cost VARCHAR,-- 건설공사금액
            disease_type VARCHAR      -- 질병종류
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS workplace_stats (
            industry_large VARCHAR,
            industry_medium VARCHAR,
            company_size VARCHAR,
            region VARCHAR,
            total_workplaces INTEGER,
            total_workers INTEGER
        )
    """)


def load_micro_csv(csv_path: str, year: int) -> int:
    """마이크로데이터 CSV를 DuckDB에 적재.

    CSV 컬럼 순서 (data.go.kr 기준):
    재해자구분, 대업종, 중업종, 발생형태, 규모, 성별, 연령대, 근무기간, 재해정도, 지역, 건설공사금액, 질병종류
    """
    con = get_connection()

    # CSV 헤더가 한글일 수 있으므로 positional로 매핑
    con.execute(f"""
        INSERT INTO micro_accidents
        SELECT
            {year} as year,
            column0 as victim_type,
            column1 as industry_large,
            column2 as industry_medium,
            column3 as accident_type,
            column4 as company_size,
            column5 as gender,
            column6 as age_group,
            column7 as tenure,
            column8 as severity,
            column9 as region,
            column10 as construction_cost,
            column11 as disease_type
        FROM read_csv('{csv_path}', header=true, auto_detect=true)
    """)

    count = con.execute("SELECT count(*) FROM micro_accidents WHERE year = ?", [year]).fetchone()[0]
    logger.info("loaded %d records for year %d", count, year)
    return count


def load_all_micro_csvs() -> int:
    """data_dir 내 모든 마이크로데이터 CSV를 적재.

    파일명 규칙: micro_YYYY.csv (예: micro_2023.csv)
    """
    data_dir = Path(settings.data_dir)
    total = 0

    for csv_file in sorted(data_dir.glob("micro_*.csv")):
        year_str = csv_file.stem.split("_")[1]
        try:
            year = int(year_str)
        except ValueError:
            logger.warning("skipping %s: cannot parse year", csv_file)
            continue
        total += load_micro_csv(str(csv_file), year)

    logger.info("total micro records loaded: %d", total)
    return total


# -- 분석 쿼리 ---------------------------------------------------------------


def get_accident_rate(industry_large: str, company_size: str, region: str) -> dict:
    """업종×규모×지역별 재해율 및 통계."""
    con = get_connection()

    total = con.execute(
        "SELECT count(*) FROM micro_accidents WHERE industry_large = ? AND company_size = ? AND region = ?",
        [industry_large, company_size, region],
    ).fetchone()[0]

    industry_total = con.execute(
        "SELECT count(*) FROM micro_accidents WHERE industry_large = ?",
        [industry_large],
    ).fetchone()[0]

    return {
        "count": total,
        "industry_total": industry_total,
        "ratio": total / industry_total if industry_total > 0 else 0,
    }


def get_top_accident_types(industry_large: str, company_size: str, region: str, limit: int = 5) -> list[dict]:
    """조건별 주요 사고 유형 Top N."""
    con = get_connection()

    rows = con.execute("""
        SELECT accident_type, count(*) as cnt,
               count(*) * 1.0 / sum(count(*)) OVER () as ratio
        FROM micro_accidents
        WHERE industry_large = ?
          AND company_size = ?
          AND region = ?
          AND accident_type != '해당없음'
          AND accident_type != '업무상질병'
        GROUP BY accident_type
        ORDER BY cnt DESC
        LIMIT ?
    """, [industry_large, company_size, region, limit]).fetchall()

    return [{"type": r[0], "count": r[1], "ratio": round(r[2], 4)} for r in rows]


def get_seasonal_risk(industry_large: str) -> dict[str, float]:
    """업종별 월별 재해 비율 (계절 위험도)."""
    con = get_connection()

    # 마이크로데이터에 월 정보가 없을 수 있음 → 연도별 집계로 대체
    # TODO: 월별 데이터가 있으면 교체
    total = con.execute(
        "SELECT count(*) FROM micro_accidents WHERE industry_large = ?",
        [industry_large],
    ).fetchone()[0]

    return {"total_accidents": total}


def get_severity_distribution(industry_large: str, company_size: str) -> list[dict]:
    """업종×규모별 재해 정도 분포."""
    con = get_connection()

    rows = con.execute("""
        SELECT severity, count(*) as cnt,
               count(*) * 1.0 / sum(count(*)) OVER () as ratio
        FROM micro_accidents
        WHERE industry_large = ? AND company_size = ?
        GROUP BY severity
        ORDER BY cnt DESC
    """, [industry_large, company_size]).fetchall()

    return [{"severity": r[0], "count": r[1], "ratio": round(r[2], 4)} for r in rows]


def get_trend(industry_large: str, company_size: str) -> list[dict]:
    """연도별 재해 추이."""
    con = get_connection()

    rows = con.execute("""
        SELECT year, count(*) as cnt
        FROM micro_accidents
        WHERE industry_large = ? AND company_size = ?
        GROUP BY year
        ORDER BY year
    """, [industry_large, company_size]).fetchall()

    return [{"year": r[0], "count": r[1]} for r in rows]
