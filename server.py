"""FastAPI server that predicts tomorrow's maximum temperature in Petah Tikva."""
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated

import joblib
import pandas as pd
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse

from features import prepare_features

PROJECT_DIR = Path(__file__).parent

app = FastAPI(
    title="Petah Tikva Weather Predictor",
    description="Predicts tomorrow's maximum temperature from today's weather.",
)

# The saved model is loaded once, when the server starts
model = joblib.load(PROJECT_DIR / "model.pkl")


@app.get("/", include_in_schema=False)
def home():
    """Show the web page."""
    return FileResponse(PROJECT_DIR / "index.html")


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
