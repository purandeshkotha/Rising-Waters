import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "flood-prediction-secret-2024")
    DEBUG = False

    DATASET_PATH = os.path.join(BASE_DIR, "dataset", "flood_dataset.csv")
    MODEL_PATH   = os.path.join(BASE_DIR, "models", "best_model.pkl")
    SCALER_PATH  = os.path.join(BASE_DIR, "models", "scaler.pkl")

    DB_PATH = os.path.join(BASE_DIR, "predictions.db")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    TEST_SIZE    = 0.2
    RANDOM_STATE = 42
    CV_FOLDS     = 5

    FEATURE_COLUMNS = [
        "AnnualRainfall",
        "CloudVisibility",
        "JuneRainfall",
        "JulyRainfall",
        "AugustRainfall",
        "SeptemberRainfall",
        "Temperature",
        "Humidity",
    ]
    TARGET_COLUMN = "Flood"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config = DevelopmentConfig()
