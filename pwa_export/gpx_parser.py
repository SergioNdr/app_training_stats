"""
gpx_parser.py — Parsea archivos GPX y extrae métricas de entrenamiento.
"""

import gpxpy
import pandas as pd
import numpy as np
from datetime import timedelta
import io


def parse_gpx(file_content: bytes, filename: str = "activity.gpx") -> dict | None:
    """
    Parsea un archivo GPX y devuelve un diccionario con métricas.

    Args:
        file_content: Contenido del archivo GPX en bytes.
        filename: Nombre del archivo para referencia.

    Returns:
        dict con las métricas extraídas, o None si falla.
    """
    try:
        gpx = gpxpy.parse(io.BytesIO(file_content))
    except Exception:
        return None

    # --- Datos básicos ---
    points = []
    heart_rates = []

    for track in gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                points.append(point)
                # Intentar extraer HR de extensiones (Garmin/Strava)
                hr = _extract_heart_rate(point)
                if hr is not None:
                    heart_rates.append(hr)

    if not points:
        return None

    # Fecha de inicio
    start_time = points[0].time
    end_time = points[-1].time

    # Distancia total (metros)
    total_distance = gpx.length_2d()

    # Tiempo total
    if start_time and end_time:
        duration = (end_time - start_time).total_seconds()
    else:
        duration = 0

    # Desnivel positivo
    elevation_gain = _calculate_elevation_gain(points)

    # Frecuencia cardíaca
    hr_avg = int(np.mean(heart_rates)) if heart_rates else None
    hr_max = int(max(heart_rates)) if heart_rates else None

    # Ritmo / Velocidad
    distance_km = total_distance / 1000
    duration_min = duration / 60

    if distance_km > 0 and duration_min > 0:
        pace_min_km = duration_min / distance_km
        speed_kmh = distance_km / (duration_min / 60)
    else:
        pace_min_km = None
        speed_kmh = None

    # Detectar tipo de actividad por velocidad
    if speed_kmh and speed_kmh > 20:
        activity_type = "Ciclismo"
    else:
        activity_type = "Carrera"

    return {
        "date": start_time,
        "type": activity_type,
        "name": filename.replace(".gpx", ""),
        "distance_km": round(distance_km, 2),
        "distance_m": round(total_distance, 0),
        "duration_min": round(duration_min, 1),
        "elevation_gain": round(elevation_gain, 0),
        "hr_avg": hr_avg,
        "hr_max": hr_max,
        "pace_min_km": round(pace_min_km, 2) if pace_min_km else None,
        "speed_kmh": round(speed_kmh, 1) if speed_kmh else None,
        "swim_style": None,
        "pace_100m_sec": None,
    }


def parse_multiple_gpx(files: list) -> pd.DataFrame:
    """
    Parsea múltiples archivos GPX y devuelve un DataFrame consolidado.

    Args:
        files: Lista de tuplas (filename, file_content_bytes).

    Returns:
        pd.DataFrame con las actividades parseadas.
    """
    records = []
    for filename, content in files:
        result = parse_gpx(content, filename)
        if result:
            records.append(result)

    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_localize(None)
    return df.sort_values("date").reset_index(drop=True)


def _extract_heart_rate(point) -> int | None:
    """Extrae la frecuencia cardíaca de las extensiones del punto GPX."""
    try:
        for ext in point.extensions:
            # Garmin TrackPointExtension
            for child in ext:
                tag = child.tag.lower()
                if "hr" in tag or "heartrate" in tag:
                    return int(child.text)
                # Buscar en sub-elementos
                for subchild in child:
                    subtag = subchild.tag.lower()
                    if "hr" in subtag or "heartrate" in subtag:
                        return int(subchild.text)
    except (AttributeError, TypeError, ValueError):
        pass
    return None


def _calculate_elevation_gain(points: list) -> float:
    """Calcula el desnivel positivo acumulado a partir de los puntos."""
    gain = 0.0
    prev_ele = None

    for point in points:
        if point.elevation is not None:
            if prev_ele is not None:
                diff = point.elevation - prev_ele
                if diff > 0:
                    gain += diff
            prev_ele = point.elevation

    return gain
