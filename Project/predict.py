import pickle
import numpy as np
import logging
from config import config

logger = logging.getLogger(__name__)


def load_artifacts():
    with open(config.MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    with open(config.SCALER_PATH, "rb") as f:
        scaler = pickle.load(f)
    return model, scaler


def predict_flood(features: dict) -> dict:
    model, scaler = load_artifacts()

    values = np.array([[features[col] for col in config.FEATURE_COLUMNS]], dtype=float)
    scaled = scaler.transform(values)

    prediction  = int(model.predict(scaled)[0])
    probability = float(model.predict_proba(scaled)[0][1]) if hasattr(model, "predict_proba") else float(prediction)

    return {
        "prediction":  prediction,
        "label":       "Flood Likely" if prediction == 1 else "No Flood",
        "probability": round(probability * 100, 2),
        "confidence":  f"{round(max(probability, 1 - probability) * 100, 2)}%",
        "flood":       prediction == 1,
    }


if __name__ == "__main__":
    sample = {
        "AnnualRainfall":    2500.0,
        "CloudVisibility":   0.85,
        "JuneRainfall":      450.0,
        "JulyRainfall":      600.0,
        "AugustRainfall":    580.0,
        "SeptemberRainfall": 300.0,
        "Temperature":       32.0,
        "Humidity":          88.0,
    }
    result = predict_flood(sample)
    print(f"\nPrediction : {result['label']}")
    print(f"Probability: {result['probability']}%")
    print(f"Confidence : {result['confidence']}")
