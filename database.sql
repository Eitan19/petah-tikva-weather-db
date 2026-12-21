-- Creates the database and the table. Safe to run more than once.
CREATE DATABASE IF NOT EXISTS weather;

USE weather;

CREATE TABLE IF NOT EXISTS predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,

    -- The request: the parameters that were sent to the model
    today DATE NOT NULL,
    max_temp DOUBLE NOT NULL,
    humidity DOUBLE NOT NULL,
    wind_speed DOUBLE NOT NULL,
    pressure DOUBLE NOT NULL,

    -- The result: the prediction that was returned
    prediction_for DATE NOT NULL,
    predicted_max_temp DOUBLE NOT NULL,

    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
