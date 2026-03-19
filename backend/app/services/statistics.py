"""통계 기반 위험도 산출 서비스."""

from app.data.duckdb_loader import (
    get_accident_rate,
    get_severity_distribution,
    get_top_accident_types,
    get_trend,
)

# 업종 코드 → 마이크로데이터 대업종명 매핑
INDUSTRY_CODE_MAP = {
    "C": "제조업",
    "F": "건설업",
    "G": "도소매업",
    "H": "운수창고통신업",
    "I": "숙박음식점업",
    "A": "농업",
    "B": "광업",
    "D": "전기가스수도업",
    "E": "하수폐기물처리업",
    "J": "출판영상통신업",
    "K": "금융보험업",
    "L": "부동산업",
    "M": "전문과학기술업",
    "N": "사업시설관리업",
    "P": "교육서비스업",
    "Q": "보건사회복지업",
}

# 근로자 수 → 마이크로데이터 규모 구간 매핑
def worker_count_to_size(count: int) -> str:
    if count < 5:
        return "5인미만"
    elif count < 10:
        return "5~9인"
    elif count < 30:
        return "10~29인"
    elif count < 50:
        return "30~49인"
    elif count < 100:
        return "50~99인"
    else:
        return "100~299인"


def analyze_risk(industry_code: str, worker_count: int, region: str) -> dict:
    industry = INDUSTRY_CODE_MAP.get(industry_code, industry_code)
    size = worker_count_to_size(worker_count)

    rate = get_accident_rate(industry, size, region)
    top_types = get_top_accident_types(industry, size, region)
    severity = get_severity_distribution(industry, size)
    trend = get_trend(industry, size)

    # 위험도 점수 산출 (동종업종 평균 대비 상대적 위치)
    industry_rate = get_accident_rate(industry, size, "")
    if industry_rate["industry_total"] > 0:
        score = min(100.0, (rate["count"] / max(industry_rate["industry_total"], 1)) * 10000)
        percentile = min(100, int(rate["ratio"] * 100))
    else:
        score = 0.0
        percentile = 0

    return {
        "score": round(score, 1),
        "percentile": percentile,
        "industry_avg": round(industry_rate["ratio"] * 100, 2) if industry_rate["industry_total"] > 0 else 0,
        "top_accident_types": top_types,
        "severity_distribution": severity,
        "trend": trend,
        "raw_stats": rate,
    }
