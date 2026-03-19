"""마이크로데이터 전처리 → XGBoost 학습용 데이터셋 생성."""

import logging

import duckdb
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from app.data.duckdb_loader import get_connection

logger = logging.getLogger(__name__)

# 사고유형 중 빈도가 너무 낮은 것은 "기타"로 묶기
MIN_ACCIDENT_TYPE_COUNT = 500

# 피처로 사용할 컬럼
FEATURE_COLS = [
    "industry_large",
    "industry_medium",
    "company_size",
    "region",
    "gender",
    "age_group",
    "tenure",
]

TARGET_COL = "accident_type"


def load_training_data() -> pd.DataFrame:
    """DuckDB에서 사고재해 데이터만 추출."""
    con = get_connection()

    df = con.execute("""
        SELECT industry_large, industry_medium, company_size, region,
               gender, age_group, tenure, accident_type
        FROM micro_accidents
        WHERE accident_type IS NOT NULL
          AND accident_type != ''
          AND accident_type != '해당없음'
          AND accident_type != '업무상질병'
    """).fetchdf()

    logger.info("loaded %d accident records", len(df))
    return df


def preprocess(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, dict[str, LabelEncoder]]:
    """전처리: 희소 클래스 병합, 레이블 인코딩."""
    # 희소 사고유형을 "기타"로 병합
    type_counts = df[TARGET_COL].value_counts()
    rare_types = type_counts[type_counts < MIN_ACCIDENT_TYPE_COUNT].index
    df = df.copy()
    df.loc[df[TARGET_COL].isin(rare_types), TARGET_COL] = "기타"

    logger.info("accident types after merge: %d", df[TARGET_COL].nunique())
    logger.info("class distribution:\n%s", df[TARGET_COL].value_counts().to_string())

    # 결측값 처리
    for col in FEATURE_COLS:
        df[col] = df[col].fillna("unknown")

    # 레이블 인코딩
    encoders: dict[str, LabelEncoder] = {}
    for col in FEATURE_COLS:
        enc = LabelEncoder()
        df[col] = enc.fit_transform(df[col].astype(str))
        encoders[col] = enc

    target_enc = LabelEncoder()
    y = pd.Series(target_enc.fit_transform(df[TARGET_COL]), name=TARGET_COL)
    encoders[TARGET_COL] = target_enc

    X = df[FEATURE_COLS]
    return X, y, encoders


def prepare_splits(
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, dict[str, LabelEncoder]]:
    """전체 파이프라인: 로드 → 전처리 → 분할."""
    df = load_training_data()
    X, y, encoders = preprocess(df)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y,
    )
    logger.info("train: %d, test: %d", len(X_train), len(X_test))
    return X_train, X_test, y_train, y_test, encoders
