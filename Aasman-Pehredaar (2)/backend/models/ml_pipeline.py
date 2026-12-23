"""Extension points for a future validated weather-risk model.

Keep forecast features, observed measurements and derived estimates separate.
This file intentionally contains no trained model or invented training data.
"""
from typing import Any

def preprocess_forecast(hourly: dict[str, list[Any]]) -> list[dict[str, Any]]:
    """Convert provider arrays into row-shaped features, preserving missing values."""
    times = hourly.get("time", [])
    keys = ("temperature_2m", "precipitation_probability", "precipitation", "wind_gusts_10m", "cape")
    return [{"time": time, **{key: hourly.get(key, [None] * len(times))[i] if i < len(hourly.get(key, [])) else None for key in keys}} for i, time in enumerate(times)]

def classify_risk(features: list[dict[str, Any]], model=None) -> dict[str, Any]:
    """Placeholder contract: connect only a validated model with documented provenance."""
    if model is None:
        return {"available": False, "reason": "No trained and evaluated model is configured."}
    prediction = model.predict(features)
    return {"available": True, "prediction": prediction, "method": "trained_model"}

def evaluate_model(model, features, labels) -> dict[str, float]:
    """Compute basic evaluation metrics once real, licensed labels are supplied."""
    from sklearn.metrics import f1_score, precision_score, recall_score
    predicted = model.predict(features)
    return {"precision": float(precision_score(labels, predicted, average="macro", zero_division=0)),
            "recall": float(recall_score(labels, predicted, average="macro", zero_division=0)),
            "f1": float(f1_score(labels, predicted, average="macro", zero_division=0))}

def explain_prediction(feature_importance: dict[str, float]) -> list[dict[str, Any]]:
    """Return model-provided feature contribution inputs in readable order."""
    return [{"feature": key, "contribution": value} for key, value in sorted(feature_importance.items(), key=lambda item: abs(item[1]), reverse=True)]
