"""학습된 모델로 사고유형 예측."""

import logging
from dataclasses import dataclass

import joblib
import numpy as np
import pandas as pd

from app.config import settings

logger = logging.getLogger(__name__)

_artifact: dict | None = None


def _load_model() -> dict:
    global _artifact
    if _artifact is None:
        _artifact = joblib.load(settings.model_path)
        logger.info("model loaded from %s", settings.model_path)
    return _artifact


@dataclass
class AccidentTypePrediction:
    accident_type: str
    probability: float


def predict_accident_types(
    industry_large: str,
    industry_medium: str,
    company_size: str,
    region: str,
    gender: str = "남",
    age_group: str = "40~49세",
    tenure: str = "1년~3년미만",
    top_k: int = 3,
) -> list[AccidentTypePrediction]:
    """사업장 조건을 입력받아 사고유형 확률 Top K를 반환."""
    artifact = _load_model()
    model = artifact["model"]
    encoders = artifact["encoders"]
    feature_cols = artifact["feature_cols"]
    classes = artifact["classes"]

    # 입력값 인코딩
    raw = {
        "industry_large": industry_large,
        "industry_medium": industry_medium,
        "company_size": company_size,
        "region": region,
        "gender": gender,
        "age_group": age_group,
        "tenure": tenure,
    }

    encoded = {}
    for col in feature_cols:
        enc = encoders[col]
        val = raw.get(col, "unknown")
        if val in enc.classes_:
            encoded[col] = enc.transform([val])[0]
        else:
            # 학습 시 없던 값 → 가장 빈번한 클래스로 대체
            encoded[col] = 0

    X = pd.DataFrame([encoded], columns=feature_cols)
    proba = model.predict_proba(X)[0]

    # Top K
    top_indices = np.argsort(proba)[::-1][:top_k]

    return [
        AccidentTypePrediction(
            accident_type=classes[idx],
            probability=round(float(proba[idx]), 4),
        )
        for idx in top_indices
    ]
