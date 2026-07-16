import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import logging

logger = logging.getLogger(__name__)


def load_dataset(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    logger.info("Dataset loaded: %d rows, %d cols", *df.shape)
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()
    df = df.dropna()
    logger.info("Cleaned: %d → %d rows", before, len(df))
    return df.reset_index(drop=True)


def remove_outliers_iqr(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    before = len(df)
    for col in columns:
        Q1, Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        IQR = Q3 - Q1
        df = df[(df[col] >= Q1 - 1.5 * IQR) & (df[col] <= Q3 + 1.5 * IQR)]
    logger.info("Outlier removal: %d → %d rows", before, len(df))
    return df.reset_index(drop=True)


def encode_target(df: pd.DataFrame, target_col: str) -> pd.DataFrame:
    if df[target_col].dtype == object:
        mapping = {"yes": 1, "no": 0, "Yes": 1, "No": 0}
        df[target_col] = df[target_col].map(mapping).fillna(df[target_col])
    df[target_col] = df[target_col].astype(int)
    return df


def split_and_scale(
    df: pd.DataFrame,
    feature_cols: list,
    target_col: str,
    test_size: float = 0.2,
    random_state: int = 42,
):
    X = df[feature_cols].values
    y = df[target_col].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test  = scaler.transform(X_test)

    logger.info("Train: %d | Test: %d", len(X_train), len(X_test))
    return X_train, X_test, y_train, y_test, scaler


def preprocess_pipeline(path: str, feature_cols: list, target_col: str, test_size=0.2, random_state=42):
    df = load_dataset(path)
    df = clean_data(df)
    df = encode_target(df, target_col)
    df = remove_outliers_iqr(df, feature_cols)
    X_train, X_test, y_train, y_test, scaler = split_and_scale(
        df, feature_cols, target_col, test_size, random_state
    )
    return X_train, X_test, y_train, y_test, scaler, df
