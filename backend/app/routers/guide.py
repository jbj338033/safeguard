from fastapi import APIRouter, Query
from pydantic import BaseModel

router = APIRouter()


class ChecklistStep(BaseModel):
    step: int
    title: str
    description: str
    required: bool
    details: list[str]


class ChecklistResponse(BaseModel):
    steps: list[ChecklistStep]
    compliance_score: int
    deadlines: list[dict[str, str]]
    applicable_laws: list[str]


RISK_ASSESSMENT_STEPS = [
    ChecklistStep(
        step=1,
        title="사전 준비",
        description="위험성평가 실시 계획 수립 및 팀 구성",
        required=True,
        details=[
            "위험성평가 실시 규정 마련",
            "평가 대상 작업 목록 작성",
            "평가 팀 구성 (사업주 + 근로자 대표 참여 필수)",
            "과거 재해사례 및 아차사고 자료 수집",
        ],
    ),
    ChecklistStep(
        step=2,
        title="유해·위험요인 파악",
        description="작업 공정별 유해·위험 요인 도출",
        required=True,
        details=[
            "작업 공정별 유해·위험요인 목록 작성",
            "사용 기계·기구·설비 목록 및 위험성 확인",
            "화학물질 사용 현황 파악 (MSDS 확인)",
            "근로자 의견 청취 (설문, 면담 등)",
        ],
    ),
    ChecklistStep(
        step=3,
        title="위험성 추정 및 결정",
        description="빈도와 강도를 기반으로 위험성 크기 판단",
        required=True,
        details=[
            "위험성 추정 (빈도 × 강도)",
            "허용 가능한 위험성 수준 설정",
            "허용 불가능한 위험성 목록 작성",
        ],
    ),
    ChecklistStep(
        step=4,
        title="감소대책 수립 및 실행",
        description="위험성 감소를 위한 구체적 대책 수립 및 이행",
        required=True,
        details=[
            "위험성 감소 대책 수립 (제거 > 대체 > 공학적 > 관리적 > 보호구)",
            "대책 실행 일정 및 담당자 지정",
            "대책 이행 후 잔류 위험성 재평가",
        ],
    ),
    ChecklistStep(
        step=5,
        title="기록 및 공유",
        description="평가 결과 문서화 및 근로자 공유",
        required=True,
        details=[
            "위험성평가 결과 기록 작성",
            "기록 보존 (5년간 의무 보존)",
            "근로자에게 결과 공유 (게시, 교육 등)",
            "정기 재평가 일정 수립 (연 1회 이상)",
        ],
    ),
]


@router.get("/checklist", response_model=ChecklistResponse)
async def get_checklist(
    industry_code: str = Query(...),
    worker_count: int = Query(...),
):
    applicable_laws = [
        "산업안전보건법 제36조 (위험성평가)",
        "산업안전보건법 시행규칙 제37조 (위험성평가 방법)",
    ]

    if worker_count >= 20:
        applicable_laws.append("산업안전보건법 제17조 (안전관리자)")
    if worker_count >= 50:
        applicable_laws.append("산업안전보건법 제15조 (안전보건관리책임자)")

    applicable_laws.append("중대재해처벌법 제4조 (사업주와 경영책임자등의 안전 및 보건 확보의무)")

    deadlines = [
        {"title": "위험성평가 미실시 과태료 시행", "date": "2027-01-01", "amount": "최대 1,000만원"},
        {"title": "근로자 참여 미보장 과태료", "date": "2027-01-01", "amount": "최대 500만원"},
        {"title": "결과 미공유 과태료", "date": "2027-01-01", "amount": "최대 500만원"},
    ]

    return ChecklistResponse(
        steps=RISK_ASSESSMENT_STEPS,
        compliance_score=0,  # TODO: 사업장 프로필 기반 산출
        deadlines=deadlines,
        applicable_laws=applicable_laws,
    )
