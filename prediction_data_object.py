"""Data Object class for the predictions table: create, read, update, delete."""
import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

# The connection details are kept in .env, which is not uploaded to Git
load_dotenv(Path(__file__).parent / ".env")


class PredictionDataObject:

    def __init__(self):
        # Connect to the MySQL database
        self.conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "weather"),
            connection_timeout=5,
        )
        self.cursor = self.conn.cursor(dictionary=True)

    # CREATE - Save a request and its prediction, and return the new ID
    def create(self, today, max_temp, humidity, wind_speed, pressure, prediction_for, predicted_max_temp):
        sql = """
        INSERT INTO predictions
            (today, max_temp, humidity, wind_speed, pressure, prediction_for, predicted_max_temp)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        values = (today, max_temp, humidity, wind_speed, pressure, prediction_for, predicted_max_temp)

        self.cursor.execute(sql, values)
        self.conn.commit()
        return self.cursor.lastrowid

    # READ - Get all predictions, newest first
    def get_all(self):
        self.cursor.execute("SELECT * FROM predictions ORDER BY id DESC")
        return self.cursor.fetchall()

    # READ - Get one prediction by ID (None if it does not exist)
    def get_by_id(self, prediction_id):
        self.cursor.execute("SELECT * FROM predictions WHERE id = %s", (prediction_id,))
        return self.cursor.fetchone()

    # UPDATE - Change the details of a saved prediction
    def update(self, prediction_id, today, max_temp, humidity, wind_speed, pressure,
               prediction_for, predicted_max_temp):
        sql = """
        UPDATE predictions
        SET today = %s, max_temp = %s, humidity = %s, wind_speed = %s, pressure = %s,
            prediction_for = %s, predicted_max_temp = %s
        WHERE id = %s
        """
        values = (today, max_temp, humidity, wind_speed, pressure,
                  prediction_for, predicted_max_temp, prediction_id)

        self.cursor.execute(sql, values)
        self.conn.commit()

    # DELETE - Delete a prediction
    def delete(self, prediction_id):
        self.cursor.execute("DELETE FROM predictions WHERE id = %s", (prediction_id,))
        self.conn.commit()

    # CLOSE - Close the database connection
    def close(self):
        self.cursor.close()
        self.conn.close()
