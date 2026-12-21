"""FastAPI server that predicts tomorrow's maximum temperature in Petah Tikva.

Every request to the model is saved in MySQL together with its prediction.
"""
import json
import logging
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated
from urllib.parse import urlencode
from urllib.request import urlopen

import joblib
import mysql.connector
import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse

from collect_data import LATITUDE, LONGITUDE
from features import prepare_features
from prediction_data_object import PredictionDataObject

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

logger = logging.getLogger("uvicorn.error")

app = FastAPI(
    title="Petah Tikva Weather Predictor",
    description="Predicts tomorrow's maximum temperature from today's weather and saves every prediction in MySQL.",
)

# The saved model is loaded once, when the server starts
model = joblib.load(PROJECT_DIR / "model.pkl")


@app.exception_handler(mysql.connector.Error)
def database_error(request: Request, error: mysql.connector.Error):
    """Return a clear answer when MySQL is not available. The full reason is in the server log."""
    logger.error("Database error: %s", error)
    return JSONResponse(status_code=503, content={"detail": "Database error"})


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
    """Predict tomorrow's maximum temperature and save the request with its result."""
    weather = pd.DataFrame({
        "Date": [today],
        "MaxTemp": [max_temp],
        "Humidity": [humidity],
        "WindSpeed": [wind_speed],
        "Pressure": [pressure],
    })
    prediction_for = today + timedelta(days=1)
    predicted_max_temp = round(float(model.predict(prepare_features(weather))[0]), 1)

    # Each request opens its own connection, because requests can run at the same time
    with closing(PredictionDataObject()) as predictions:
        prediction_id = predictions.create(
            today, max_temp, humidity, wind_speed, pressure, prediction_for, predicted_max_temp
        )

    return {
        "Prediction ID": prediction_id,
        "Prediction For": prediction_for,
        "Predicted Max Temperature": predicted_max_temp,
    }


@app.get("/predictions")
def saved_predictions():
    """Return all the requests and predictions saved in the database, newest first."""
    with closing(PredictionDataObject()) as predictions:
        return predictions.get_all()
