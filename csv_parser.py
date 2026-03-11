"""
csv_parser.py — Parsea archivos CSV con actividades manuales (natación/gimnasio).

Formato CSV esperado:
    fecha,tipo,distancia_m,tiempo_min,estilo,fc_media,fc_max
    2026-03-01,Natación,1500,30,Crol,135,155

Columnas opcionales: estilo, fc_media, fc_max.
"""

import pandas as pd
import io


# Mapeo de nombres de columna que el usuario podría usar
_COLUMN_ALIASES = {
    "fecha": "date",
    "date": "date",
    "tipo": "type",
    "type": "type",
    "actividad": "type",
    "distancia_m": "distance_m",
    "distance_m": "distance_m",
    "metros": "distance_m",
    "distancia": "distance_m",
    "tiempo_min": "duration_min",
    "time_min": "duration_min",
    "duration_min": "duration_min",
    "tiempo": "duration_min",
    "estilo": "swim_style",
    "style": "swim_style",
    "swim_style": "swim_style",
    "fc_media": "hr_avg",
    "hr_avg": "hr_avg",
    "fc_avg": "hr_avg",
    "fc_max": "hr_max",
    "hr_max": "hr_max",
    "nombre": "name",
    "name": "name",
}


def parse_csv(file_content: bytes, filename: str = "manual.csv") -> pd.DataFrame:
    """
    Parsea un archivo CSV con actividades manuales y lo normaliza.

    Args:
        file_content: Contenido del archivo CSV en bytes.
        filename: Nombre del archivo.

    Returns:
        pd.DataFrame normalizado.
    """
    try:
        # Intentar con diferentes separadores
        text = file_content.decode("utf-8-sig")  # Soporta BOM de Excel
        for sep in [",", ";", "\t"]:
            try:
                df = pd.read_csv(io.StringIO(text), sep=sep)
                if len(df.columns) > 1:
                    break
            except Exception:
                continue
        else:
            return pd.DataFrame()
    except Exception:
        return pd.DataFrame()

    if df.empty:
        return pd.DataFrame()

    # Normalizar nombres de columnas
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns={k: v for k, v in _COLUMN_ALIASES.items() if k in df.columns})

    # Asegurar columnas requeridas
    if "date" not in df.columns or "duration_min" not in df.columns:
        return pd.DataFrame()

    # Parsear fecha
    df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["date"])

    # Defaults
    if "type" not in df.columns:
        df["type"] = "Natación"
    if "name" not in df.columns:
        df["name"] = filename.replace(".csv", "")
    if "distance_m" not in df.columns:
        df["distance_m"] = 0
    if "swim_style" not in df.columns:
        df["swim_style"] = None
    if "hr_avg" not in df.columns:
        df["hr_avg"] = None
    if "hr_max" not in df.columns:
        df["hr_max"] = None

    # Campos derivados
    df["distance_km"] = df["distance_m"] / 1000
    df["elevation_gain"] = 0
    df["speed_kmh"] = None
    df["pace_min_km"] = None

    # Ritmo por 100m para natación
    mask_swim = df["type"].str.lower().str.contains("nataci|swim|nado", na=False)
    df.loc[mask_swim, "pace_100m_sec"] = df.loc[mask_swim].apply(
        lambda r: round((r["duration_min"] * 60) / (r["distance_m"] / 100), 1)
        if r["distance_m"] > 0 else None,
        axis=1,
    )
    df.loc[~mask_swim, "pace_100m_sec"] = None

    # Columnas en el orden estándar
    standard_cols = [
        "date", "type", "name", "distance_km", "distance_m",
        "duration_min", "elevation_gain", "hr_avg", "hr_max",
        "pace_min_km", "speed_kmh", "swim_style", "pace_100m_sec",
    ]
    for col in standard_cols:
        if col not in df.columns:
            df[col] = None

    return df[standard_cols].sort_values("date").reset_index(drop=True)
