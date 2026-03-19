from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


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
async def analyze_risk(req: RiskRequest):
    # TODO: implement
    raise NotImplementedError
