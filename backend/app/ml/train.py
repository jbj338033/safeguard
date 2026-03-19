"""XGBoost 사고유형 분류 모델 학습.

사용법:
    python -m app.ml.train
"""

import json
import logging
import sys
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import classification_report, f1_score
from xgboost import XGBClassifier

from app.config import settings
from app.ml.preprocess import FEATURE_COLS, TARGET_COL, prepare_splits

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def train() -> None:
    logger.info("preparing data...")
    X_train, X_test, y_train, y_test, encoders = prepare_splits()

    n_classes = len(encoders[TARGET_COL].classes_)
    logger.info("training XGBoost with %d classes...", n_classes)

    model = XGBClassifier(
        n_estimators=300,
        max_depth=8,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="multi:softprob",
        num_class=n_classes,
        eval_metric="mlogloss",
        tree_method="hist",
        enable_categorical=False,
        random_state=42,
        n_jobs=-1,
    )

    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=50,
    )

    # 평가
    y_pred = model.predict(X_test)
    f1 = f1_score(y_test, y_pred, average="weighted")
    logger.info("weighted F1: %.4f", f1)

    report = classification_report(
        y_test, y_pred,
        target_names=encoders[TARGET_COL].classes_,
        output_dict=True,
    )
    logger.info("classification report:\n%s",
                classification_report(y_test, y_pred, target_names=encoders[TARGET_COL].classes_))

    # 피처 중요도
    importance = dict(zip(FEATURE_COLS, model.feature_importances_.tolist()))
    logger.info("feature importance: %s", importance)

    # 저장
    out_dir = Path(settings.model_path).parent
    out_dir.mkdir(parents=True, exist_ok=True)

    artifact = {
        "model": model,
        "encoders": encoders,
        "feature_cols": FEATURE_COLS,
        "target_col": TARGET_COL,
        "classes": encoders[TARGET_COL].classes_.tolist(),
        "f1_weighted": f1,
        "feature_importance": importance,
    }

    joblib.dump(artifact, settings.model_path)
    logger.info("model saved to %s", settings.model_path)

    # 메트릭도 JSON으로 저장
    metrics_path = out_dir / "metrics.json"
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump({
            "f1_weighted": f1,
            "n_classes": n_classes,
            "train_size": len(X_train),
            "test_size": len(X_test),
            "feature_importance": importance,
            "per_class": {k: v for k, v in report.items() if k not in ("accuracy", "macro avg", "weighted avg")},
        }, f, ensure_ascii=False, indent=2)

    logger.info("metrics saved to %s", metrics_path)


if __name__ == "__main__":
    train()
