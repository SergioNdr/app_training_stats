"""
mock_data.py — Genera 10 actividades deportivas de prueba (ciclismo, carrera, natación).
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)


def generate_mock_data() -> pd.DataFrame:
    """Genera un DataFrame con 10 actividades deportivas variadas."""

    base_date = datetime(2026, 2, 1)
    activities = []

    # --- 4 actividades de ciclismo ---
    cycling_configs = [
        {"name": "Ruta montaña", "dist_km": 62.3, "time_min": 145, "elev": 980, "hr_avg": 148, "hr_max": 178},
        {"name": "Rodaje suave", "dist_km": 35.1, "time_min": 75, "elev": 210, "hr_avg": 128, "hr_max": 145},
        {"name": "Intervalos bici", "dist_km": 40.5, "time_min": 90, "elev": 450, "hr_avg": 155, "hr_max": 185},
        {"name": "Gran fondo", "dist_km": 105.2, "time_min": 240, "elev": 1520, "hr_avg": 142, "hr_max": 172},
    ]
    for i, cfg in enumerate(cycling_configs):
        date = base_date + timedelta(days=i * 3 + random.randint(0, 2))
        speed = cfg["dist_km"] / (cfg["time_min"] / 60)
        activities.append({
            "date": date,
            "type": "Ciclismo",
            "name": cfg["name"],
            "distance_km": cfg["dist_km"],
            "distance_m": cfg["dist_km"] * 1000,
            "duration_min": cfg["time_min"],
            "elevation_gain": cfg["elev"],
            "hr_avg": cfg["hr_avg"],
            "hr_max": cfg["hr_max"],
            "pace_min_km": None,
            "speed_kmh": round(speed, 1),
            "swim_style": None,
            "pace_100m_sec": None,
        })

    # --- 3 actividades de carrera ---
    running_configs = [
        {"name": "Carrera continua", "dist_km": 10.2, "time_min": 52, "elev": 85, "hr_avg": 152, "hr_max": 168},
        {"name": "Series 1km", "dist_km": 8.5, "time_min": 42, "elev": 40, "hr_avg": 162, "hr_max": 188},
        {"name": "Tirada larga", "dist_km": 18.0, "time_min": 102, "elev": 195, "hr_avg": 145, "hr_max": 165},
    ]
    for i, cfg in enumerate(running_configs):
        date = base_date + timedelta(days=12 + i * 4 + random.randint(0, 2))
        pace = cfg["time_min"] / cfg["dist_km"]
        activities.append({
            "date": date,
            "type": "Carrera",
            "name": cfg["name"],
            "distance_km": cfg["dist_km"],
            "distance_m": cfg["dist_km"] * 1000,
            "duration_min": cfg["time_min"],
            "elevation_gain": cfg["elev"],
            "hr_avg": cfg["hr_avg"],
            "hr_max": cfg["hr_max"],
            "pace_min_km": round(pace, 2),
            "speed_kmh": round(cfg["dist_km"] / (cfg["time_min"] / 60), 1),
            "swim_style": None,
            "pace_100m_sec": None,
        })

    # --- 3 actividades de natación ---
    swimming_configs = [
        {"name": "Técnica crol", "dist_m": 1500, "time_min": 30, "style": "Crol", "hr_avg": 135, "hr_max": 155},
        {"name": "Series espalda", "dist_m": 1200, "time_min": 28, "style": "Espalda", "hr_avg": 130, "hr_max": 148},
        {"name": "Mixto largo", "dist_m": 2000, "time_min": 42, "style": "Mixto", "hr_avg": 140, "hr_max": 162},
    ]
    for i, cfg in enumerate(swimming_configs):
        date = base_date + timedelta(days=25 + i * 3 + random.randint(0, 1))
        pace_100 = (cfg["time_min"] * 60) / (cfg["dist_m"] / 100)
        activities.append({
            "date": date,
            "type": "Natación",
            "name": cfg["name"],
            "distance_km": cfg["dist_m"] / 1000,
            "distance_m": cfg["dist_m"],
            "duration_min": cfg["time_min"],
            "elevation_gain": 0,
            "hr_avg": cfg["hr_avg"],
            "hr_max": cfg["hr_max"],
            "pace_min_km": None,
            "speed_kmh": None,
            "swim_style": cfg["style"],
            "pace_100m_sec": round(pace_100, 1),
        })

    df = pd.DataFrame(activities)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = generate_mock_data()
    print(df.to_string())
