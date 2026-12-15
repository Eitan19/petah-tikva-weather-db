"""FastAPI server that predicts tomorrow's maximum temperature in Petah Tikva."""
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated

import joblib
import pandas as pd
from fastapi import FastAPI, Query

from features import prepare_features

MODEL_PATH = Path(__file__).parent / "model.pkl"
EXAMPLE = "/predict?today=2026-07-15&max_temp=32&humidity=65&wind_speed=15&pressure=1001"

app = FastAPI(
    title="Petah Tikva Weather Predictor",
    description="Predicts tomorrow's maximum temperature from today's weather.",
)

# The saved model is loaded once, when the server starts
model = joblib.load(MODEL_PATH)


@app.get("/")
def home():
    """Explain how to use the server."""
    return {"message": "Petah Tikva Weather Predictor is running", "example": EXAMPLE, "docs": "/docs"}


@app.get("/predict")
def predict(
    today: Annotated[date, Query(description="Today's date (YYYY-MM-DD)")],
    max_temp: Annotated[float, Query(ge=0, le=50, description="Today's maximum temperature (°C)")],
    humidity: Annotated[float, Query(ge=0, le=100, description="Today's average humidity (%)")],
    wind_speed: Annotated[float, Query(ge=0, le=100, description="Today's maximum wind speed (km/h)")],
    pressure: Annotated[float, Query(ge=980, le=1040, description="Today's average surface pressure (hPa)")],
):
    """Return the predicted maximum temperature for tomorrow."""
    weather = pd.DataFrame({
        "Date": [today],
        "MaxTemp": [max_temp],
        "Humidity": [humidity],
        "WindSpeed": [wind_speed],
        "Pressure": [pressure],
    })
    prediction = model.predict(prepare_features(weather))[0]

    return {
        "Prediction For": today + timedelta(days=1),
        "Predicted Max Temperature": round(float(prediction), 1),
    }
