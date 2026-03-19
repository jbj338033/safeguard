from fastapi import APIRouter
from pydantic import BaseModel

from app.ml.predict import predict_accident_types
from app.services.statistics import INDUSTRY_CODE_MAP, analyze_risk, worker_count_to_size

router = APIRouter()

# 사고유형별 기본 예방 조치 매핑
PREVENTION_MEASURES: dict[str, list[str]] = {
    "떨어짐": ["추락방호망 설치", "안전대 착용 의무화", "작업발판 점검"],
    "넘어짐": ["바닥 미끄럼 방지 조치", "정리정돈 생활화", "통로 장애물 제거"],
    "끼임": ["방호장치 설치 확인", "기계 정비 시 잠금장치(LOTO)", "회전체 접근 금지"],
    "부딪힘": ["안전모 착용", "작업 반경 내 출입 통제", "경고 표지판 설치"],
    "맞음": ["낙하물 방지망 설치", "안전모 착용 의무화", "상부 작업 시 하부 통제"],
    "절단베임찔림": ["보호장갑 착용", "절단 공구 안전장치 확인", "작업 전 날 상태 점검"],
    "감전": ["접지 상태 점검", "절연용 보호구 착용", "전기작업 자격자 배치"],
    "화재폭발": ["소화기 비치 및 점검", "인화성 물질 관리", "방폭형 전기기기 사용"],
    "무너짐": ["토사붕괴 방지 조치", "지보공 설치", "굴착 작업 전 지반 조사"],
}


class RiskRequest(BaseModel):
    industry_code: str
    worker_count: int
    region: str


class AccidentPrediction(BaseModel):
    type: str
    probability: float
    prevention_measures: list[str]


class RiskResponse(BaseModel):
    score: float
    percentile: int
    industry_avg: float
    top_accidents: list[AccidentPrediction]
    seasonal_risk: dict[str, float]
    trend: list[dict]


@router.post("/analyze", response_model=RiskResponse)
async def analyze(req: RiskRequest):
    # 통계 기반 분석
    stats = analyze_risk(req.industry_code, req.worker_count, req.region)

    # ML 기반 사고유형 예측
    industry = INDUSTRY_CODE_MAP.get(req.industry_code, req.industry_code)
    size = worker_count_to_size(req.worker_count)

    predictions = predict_accident_types(
        industry_large=industry,
        industry_medium="",
        company_size=size,
        region=req.region,
    )

    top_accidents = [
        AccidentPrediction(
            type=p.accident_type,
            probability=p.probability,
            prevention_measures=PREVENTION_MEASURES.get(p.accident_type, ["안전 점검 실시", "안전교육 강화"]),
        )
        for p in predictions
    ]

    return RiskResponse(
        score=stats["score"],
        percentile=stats["percentile"],
        industry_avg=stats["industry_avg"],
        top_accidents=top_accidents,
        seasonal_risk=stats.get("seasonal_risk", {}),
        trend=stats["trend"],
    )
