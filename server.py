"""FastAPI server that predicts tomorrow's maximum temperature in Petah Tikva."""
import json
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated
from urllib.parse import urlencode
from urllib.request import urlopen

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

from collect_data import LATITUDE, LONGITUDE
from features import prepare_features

PROJECT_DIR = Path(__file__).parent
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Name in the Open-Meteo API -> parameter name in /predict
TODAY_FIELDS = {
    "time": "today",
    "temperature_2m_max": "max_temp",
    "relative_humidity_2m_mean": "humidity",
    "wind_speed_10m_max": "wind_speed",
    "surface_pressure_mean": "pressure",
}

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


@app.get("/today")
def today_weather():
    """Return today's weather in Petah Tikva, ready to be sent to /predict."""
    query = urlencode({
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": ",".join(name for name in TODAY_FIELDS if name != "time"),
        "timezone": "Asia/Jerusalem",
        "forecast_days": 1,
    })
    try:
        with urlopen(f"{FORECAST_URL}?{query}", timeout=10) as response:
            daily = json.load(response)["daily"]
        weather = {field: daily[name][0] for name, field in TODAY_FIELDS.items()}
    except (OSError, ValueError, KeyError, IndexError) as error:
        raise HTTPException(status_code=502, detail="Today's weather is not available") from error

    if None in weather.values():
        raise HTTPException(status_code=502, detail="Today's weather is incomplete")
    return weather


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
