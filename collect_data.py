"""Collect daily weather history for Petah Tikva from the Open-Meteo archive.

Creates two files:
    data.csv     - 2017-2025, used to train and evaluate the model
    new_data.csv - January-November 2026, used only to test the saved model
"""
import json
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

API_URL = "https://archive-api.open-meteo.com/v1/archive"
LATITUDE, LONGITUDE = 32.087, 34.887

# Name in the API -> column name in our files
COLUMNS = {
    "time": "Date",
    "temperature_2m_max": "MaxTemp",
    "relative_humidity_2m_mean": "Humidity",
    "wind_speed_10m_max": "WindSpeed",
    "surface_pressure_mean": "Pressure",
}


def collect(start_date, end_date):
    """Download the weather between two dates and add the next day's maximum."""
    query = urlencode({
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": start_date,
        "end_date": end_date,
        "daily": ",".join(name for name in COLUMNS if name != "time"),
        "timezone": "Asia/Jerusalem",
    })
    with urlopen(f"{API_URL}?{query}", timeout=60) as response:
        daily = json.load(response)["daily"]

    weather = pd.DataFrame(daily).rename(columns=COLUMNS)

    # The value we want to predict: the maximum temperature of the following day
    weather["TomorrowMaxTemp"] = weather["MaxTemp"].shift(-1)

    # The last day has no "tomorrow", so it is dropped
    return weather.dropna()


if __name__ == "__main__":
    for file_name, start_date, end_date in [
        ("data.csv", "2017-01-01", "2025-12-31"),
        ("new_data.csv", "2026-01-01", "2026-11-30"),
    ]:
        weather = collect(start_date, end_date)
        weather.to_csv(file_name, index=False)
        print(f"{file_name}: {len(weather)} days saved")
