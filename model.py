from __future__ import annotations

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.preprocessing import MinMaxScaler


def _create_dataset(sequence: np.ndarray, look_back: int = 60):
    X, y = [], []
    for i in range(len(sequence) - look_back - 1):
        X.append(sequence[i : i + look_back, 0])
        y.append(sequence[i + look_back, 0])
    return np.array(X), np.array(y)


def train_model(csv_path: str, *, model_path: str = "model.h5", scaler_path: str = "scaler.save"):
    df = pd.read_csv(csv_path)
    prices = df["close"].astype(float).values.reshape(-1, 1)

    scaler = MinMaxScaler(feature_range=(0, 1))
    dataset = scaler.fit_transform(prices)

    look_back = 60
    X, y = _create_dataset(dataset, look_back)
    X = np.reshape(X, (X.shape[0], X.shape[1], 1))

    model = tf.keras.Sequential(
        [
            tf.keras.layers.LSTM(50, return_sequences=True, input_shape=(look_back, 1)),
            tf.keras.layers.LSTM(50),
            tf.keras.layers.Dense(1),
        ]
    )

    model.compile(optimizer="adam", loss="mean_squared_error")
    model.fit(X, y, epochs=10, batch_size=32, verbose=2)

    model.save(model_path)
    joblib.dump(scaler, scaler_path)
    print(f"Model saved to {model_path}; scaler saved to {scaler_path}")


def predict_next(model_path: str, scaler_path: str, recent_prices: np.ndarray) -> float:
    """Predict the next price based on the last 60 closes."""
    model = tf.keras.models.load_model(model_path)
    scaler: MinMaxScaler = joblib.load(scaler_path)

    input_scaled = scaler.transform(recent_prices.reshape(-1, 1))[-60:]
    X = np.reshape(input_scaled, (1, 60, 1))
    pred_scaled = model.predict(X, verbose=0)
    pred_price = scaler.inverse_transform(pred_scaled)
    return float(pred_price[0][0])