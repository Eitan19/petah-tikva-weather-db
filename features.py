"""Prepare the model inputs. Shared by the notebooks and the server."""
import numpy as np
import pandas as pd

WEATHER_COLUMNS = ["MaxTemp", "Humidity", "WindSpeed", "Pressure"]


def prepare_features(weather):
    """Return the weather columns plus two columns that describe the season.

    The day of the year is placed on a circle (sine and cosine), so that
    December 31 and January 1 are close to each other.
    """
    day_of_year = pd.to_datetime(weather["Date"]).dt.dayofyear
    angle = 2 * np.pi * day_of_year / 365.25

    features = weather[WEATHER_COLUMNS].copy()
    features["SeasonSin"] = np.sin(angle)
    features["SeasonCos"] = np.cos(angle)
    return features
