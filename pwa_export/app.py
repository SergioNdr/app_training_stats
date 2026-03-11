"""
app.py — Dashboard de Análisis de Entrenamiento Deportivo
=========================================================
Aplicación Streamlit con 4 vistas: Vista General, Análisis de Esfuerzo,
Análisis de Natación y Gestión de Datos.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

from mock_data import generate_mock_data
from gpx_parser import parse_gpx, parse_multiple_gpx
from csv_parser import parse_csv

# ───────────────────────────── CONFIG ─────────────────────────────

st.set_page_config(
    page_title="🏋️ Training Analytics",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Color palette
COLORS = {
    "Ciclismo": "#00D4AA",
    "Carrera": "#FF6B35",
    "Natación": "#4ECDC4",
    "accent": "#FF6B35",
    "bg_card": "#1A1F2E",
    "text": "#FAFAFA",
    "muted": "#8892A0",
}

HR_ZONES = {
    "Z1 — Recuperación": (0, 120),
    "Z2 — Aeróbico": (120, 140),
    "Z3 — Tempo": (140, 155),
    "Z4 — Umbral": (155, 170),
    "Z5 — VO2max": (170, 220),
}

HR_ZONE_COLORS = ["#4ECDC4", "#2ECC71", "#F1C40F", "#E67E22", "#E74C3C"]

# ───────────────────────────── CUSTOM CSS ─────────────────────────────

st.markdown("""
<style>
    /* Global */
    .stApp { background-color: #0E1117; }
    
    /* Mobile-first adjustments */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 5rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        max-width: 100vw;
        overflow-x: hidden;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1A1F2E 0%, #252B3B 100%);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 12px;
        padding: 12px 15px; /* Smaller padding for mobile */
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        margin-bottom: 10px;
    }
    div[data-testid="stMetric"] label {
        color: #8892A0 !important;
        font-size: 0.75rem !important; /* Smaller text for mobile */
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #FAFAFA !important;
        font-weight: 700 !important;
        font-size: 1.5rem !important; /* Adjusted for mobile */
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #141824 0%, #0E1117 100%);
        border-right: 1px solid rgba(255,255,255,0.05);
    }
    
    /* Make File Uploaders Touch-Friendly */
    .stFileUploader > div {
        padding: 2rem 1rem !important;
        border: 2px dashed #FF6B35 !important;
        border-radius: 12px !important;
        background-color: rgba(255, 107, 53, 0.05) !important;
    }
    .stFileUploader label {
        font-size: 1.1rem !important;
        font-weight: 600 !important;
    }

    /* Radio pills */
    div[role="radiogroup"] {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }
    div[role="radiogroup"] > label {
        background: #1A1F2E !important;
        border-radius: 8px !important;
        padding: 12px 16px !important; /* Larger touch target */
        border: 1px solid rgba(255,255,255,0.06) !important;
        margin-right: 0px !important;
        flex: 1 1 calc(50% - 8px); /* 2 columns on mobile if possible */
        text-align: center;
        justify-content: center;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        flex-wrap: wrap;
    }
    .stTabs [data-baseweb="tab"] {
        background: #1A1F2E;
        border-radius: 8px;
        padding: 12px 10px; /* Touch-friendly padding */
        border: 1px solid rgba(255,255,255,0.06);
        flex: 1 1 auto;
        text-align: center;
        font-size: 0.85rem;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #FF6B35 0%, #FF8F65 100%) !important;
    }
    
    /* Dataframe */
    .stDataFrame { border-radius: 12px; overflow-x: auto; }
    
    /* Headers */
    h1 { font-size: 2rem !important; line-height: 1.2 !important; }
    h2 { font-size: 1.5rem !important; }
    h3 { font-size: 1.25rem !important; font-weight: 700 !important; }
    
    /* Dividers */
    hr { border-color: rgba(255,255,255,0.06) !important; margin: 1em 0 !important; }

    /* Hide Streamlit components not needed in PWA */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>

<!-- Inject PWA Meta Tags -->
<script>
    // Add manifest
    if(!document.querySelector('link[rel="manifest"]')) {
        const manifestLink = document.createElement('link');
        manifestLink.rel = 'manifest';
        manifestLink.href = 'manifest.json';
        document.head.appendChild(manifestLink);
    }
    // Add theme color
    if(!document.querySelector('meta[name="theme-color"]')) {
        const themeMeta = document.createElement('meta');
        themeMeta.name = 'theme-color';
        themeMeta.content = '#FF6B35';
        document.head.appendChild(themeMeta);
    }
    // Add apple touch icon
    if(!document.querySelector('link[rel="apple-touch-icon"]')) {
        const appleIcon = document.createElement('link');
        appleIcon.rel = 'apple-touch-icon';
        appleIcon.href = 'icon-192.png';
        document.head.appendChild(appleIcon);
    }
    // Register Service Worker
    if ('serviceWorker' in navigator) {
        window.addEventListener('load', function() {
            navigator.serviceWorker.register('sw.js').then(function(registration) {
                console.log('ServiceWorker registration successful with scope: ', registration.scope);
            }, function(err) {
                console.log('ServiceWorker registration failed: ', err);
            });
        });
    }
</script>
""", unsafe_allow_html=True)

# ───────────────────────────── PLOTLY LAYOUT TEMPLATE ─────────────────────────

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#FAFAFA", family="Inter, sans-serif"),
    margin=dict(l=40, r=20, t=50, b=40),
    legend=dict(
        bgcolor="rgba(26,31,46,0.8)",
        bordercolor="rgba(255,255,255,0.06)",
        borderwidth=1,
        font=dict(size=11),
    ),
    xaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.05)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.05)"),
)


# ───────────────────────────── DATA LOADING ─────────────────────────────

@st.cache_data
def load_mock():
    return generate_mock_data()


def _build_full_dataset() -> pd.DataFrame:
    """Construye el dataset completo con IDs y fuente, luego aplica eliminaciones."""
    parts = []

    # Mock data
    mock = load_mock().copy()
    mock["_source"] = "🎲 Mock"
    parts.append(mock)

    # GPX files
    if "gpx_data" in st.session_state and not st.session_state.gpx_data.empty:
        gpx = st.session_state.gpx_data.copy()
        gpx["_source"] = "📍 GPX"
        parts.append(gpx)

    # CSV files
    if "csv_data" in st.session_state and not st.session_state.csv_data.empty:
        csv_df = st.session_state.csv_data.copy()
        csv_df["_source"] = "📄 CSV"
        parts.append(csv_df)

    df = pd.concat(parts, ignore_index=True)
    df = df.sort_values("date").reset_index(drop=True)

    # Assign stable IDs based on row content
    df["_id"] = df.apply(
        lambda r: f"{r['_source']}|{r['date']}|{r['name']}|{r['distance_km']}", axis=1
    )

    # Apply deletions
    deleted = st.session_state.get("deleted_ids", set())
    if deleted:
        df = df[~df["_id"].isin(deleted)].reset_index(drop=True)

    return df


def get_combined_data() -> pd.DataFrame:
    """Returns the active dataset (without internal columns)."""
    df = _build_full_dataset()
    return df.drop(columns=["_id", "_source"], errors="ignore")


# ───────────────────────────── SIDEBAR ─────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown("## 🏋️ Training Analytics")
        st.markdown("---")

        page = st.radio(
            "📊 Navegación",
            ["🏠 Vista General", "❤️ Análisis de Esfuerzo", "🏊 Análisis de Natación", "📂 Gestión de Datos"],
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("### 📁 Subir Archivos")

        # GPX uploader
        gpx_files = st.file_uploader(
            "Archivos GPX",
            type=["gpx"],
            accept_multiple_files=True,
            help="Sube archivos .gpx exportados de Strava, Garmin, etc.",
        )
        if gpx_files:
            file_list = [(f.name, f.read()) for f in gpx_files]
            st.session_state.gpx_data = parse_multiple_gpx(file_list)
            if not st.session_state.gpx_data.empty:
                st.success(f"✅ {len(st.session_state.gpx_data)} actividades GPX cargadas")
            else:
                st.warning("⚠️ No se pudieron parsear los archivos GPX")

        # CSV uploader
        csv_file = st.file_uploader(
            "Archivo CSV (natación/manual)",
            type=["csv"],
            help="Columnas: fecha, tipo, distancia_m, tiempo_min, estilo, fc_media, fc_max",
        )
        if csv_file:
            st.session_state.csv_data = parse_csv(csv_file.read(), csv_file.name)
            if not st.session_state.csv_data.empty:
                st.success(f"✅ {len(st.session_state.csv_data)} actividades CSV cargadas")
            else:
                st.warning("⚠️ No se pudo parsear el archivo CSV")

        st.markdown("---")
        st.markdown(
            "<div style='text-align:center;color:#8892A0;font-size:0.75rem;'>"
            "Training Analytics v1.0<br>Mock data: 10 actividades</div>",
            unsafe_allow_html=True,
        )

    return page


# ───────────────────────────── HELPERS ─────────────────────────────

def format_duration(minutes: float) -> str:
    h, m = divmod(int(minutes), 60)
    return f"{h}h {m:02d}m" if h > 0 else f"{m}m"


def format_pace(pace_min_km: float) -> str:
    m, s = divmod(int(pace_min_km * 60), 60)
    return f"{m}:{s:02d} /km"


def format_pace_100m(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    return f"{m}:{s:02d} /100m"


# ───────────────────────────── PAGE 1: VISTA GENERAL ─────────────────────────

def render_overview(df: pd.DataFrame):
    st.markdown("# 🏠 Vista General")
    st.markdown("Resumen completo de tu actividad deportiva")
    st.markdown("")

    # ── KPIs ──
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🏃 Actividades", len(df))
    with col2:
        total_dist = df["distance_km"].sum()
        st.metric("📏 Distancia Total", f"{total_dist:.1f} km")
    with col3:
        total_time = df["duration_min"].sum()
        st.metric("⏱️ Tiempo Total", format_duration(total_time))
    with col4:
        total_elev = df["elevation_gain"].sum()
        st.metric("⛰️ Desnivel Total", f"{total_elev:,.0f} m")

    st.markdown("")

    # ── Timeframe selector ──
    period = st.radio(
        "Agrupar por:",
        ["Semanal", "Mensual"],
        horizontal=True,
        key="overview_period",
    )

    col_left, col_right = st.columns(2)

    # ── Distance chart ──
    with col_left:
        st.markdown("### 📊 Distancia por Periodo")
        df_period = df.copy()
        if period == "Semanal":
            df_period["period"] = df_period["date"].dt.isocalendar().week.astype(str).apply(lambda w: f"Sem {w}")
        else:
            df_period["period"] = df_period["date"].dt.strftime("%Y-%m")

        dist_by_period = (
            df_period.groupby(["period", "type"])["distance_km"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            dist_by_period,
            x="period",
            y="distance_km",
            color="type",
            color_discrete_map=COLORS,
            barmode="stack",
            labels={"distance_km": "Distancia (km)", "period": "", "type": "Tipo"},
        )
        fig.update_layout(**PLOTLY_LAYOUT, height=380)
        st.plotly_chart(fig, use_container_width=True)

    # ── Time chart ──
    with col_right:
        st.markdown("### ⏱️ Tiempo por Periodo")
        time_by_period = (
            df_period.groupby(["period", "type"])["duration_min"]
            .sum()
            .reset_index()
        )
        time_by_period["duration_h"] = time_by_period["duration_min"] / 60

        fig = px.bar(
            time_by_period,
            x="period",
            y="duration_h",
            color="type",
            color_discrete_map=COLORS,
            barmode="stack",
            labels={"duration_h": "Tiempo (horas)", "period": "", "type": "Tipo"},
        )
        fig.update_layout(**PLOTLY_LAYOUT, height=380)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # ── Activity split chart ──
    col_chart, col_table = st.columns([1, 2])

    with col_chart:
        st.markdown("### 🎯 Distribución por Actividad")
        type_counts = df["type"].value_counts().reset_index()
        type_counts.columns = ["type", "count"]

        fig = px.pie(
            type_counts,
            values="count",
            names="type",
            color="type",
            color_discrete_map=COLORS,
            hole=0.5,
        )
        fig.update_traces(
            textposition="outside",
            textinfo="label+percent",
            textfont_size=13,
        )
        fig.update_layout(**PLOTLY_LAYOUT, height=350, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # ── Activity table ──
    with col_table:
        st.markdown("### 📋 Historial de Actividades")
        display_df = df[["date", "type", "name", "distance_km", "duration_min", "elevation_gain", "hr_avg"]].copy()
        display_df["date"] = display_df["date"].dt.strftime("%d/%m/%Y")
        display_df["duration_min"] = display_df["duration_min"].apply(format_duration)
        display_df.columns = ["Fecha", "Tipo", "Nombre", "Dist. (km)", "Duración", "Desnivel (m)", "FC Media"]
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=350,
        )


# ───────────────────────────── PAGE 2: ANÁLISIS DE ESFUERZO ─────────────────

def render_effort(df: pd.DataFrame):
    st.markdown("# ❤️ Análisis de Esfuerzo")
    st.markdown("Zonas de frecuencia cardíaca y carga de entrenamiento")
    st.markdown("")

    # Filtrar actividades con datos de FC
    df_hr = df.dropna(subset=["hr_avg"])
    if df_hr.empty:
        st.warning("No hay datos de frecuencia cardíaca disponibles.")
        return

    # ── KPIs ──
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("❤️ FC Media Global", f"{df_hr['hr_avg'].mean():.0f} bpm")
    with col2:
        st.metric("🔺 FC Máxima Registrada", f"{df_hr['hr_max'].max():.0f} bpm")
    with col3:
        # TRIMP simplificado = duración × (FC_avg / FC_max) × factor
        trimp_values = df_hr.apply(
            lambda r: r["duration_min"] * (r["hr_avg"] / 190) * 1.0
            if pd.notna(r["hr_avg"]) else 0,
            axis=1,
        )
        st.metric("📈 TRIMP Total", f"{trimp_values.sum():.0f}")
    with col4:
        st.metric("📊 Sesiones con FC", f"{len(df_hr)}")

    st.markdown("")

    col_left, col_right = st.columns(2)

    # ── HR Zones chart ──
    with col_left:
        st.markdown("### 🎯 Distribución por Zonas de FC")

        zone_minutes = []
        for zone_name, (low, high) in HR_ZONES.items():
            # Estimar minutos en cada zona basado en FC media de la sesión
            zone_min = df_hr[
                (df_hr["hr_avg"] >= low) & (df_hr["hr_avg"] < high)
            ]["duration_min"].sum()
            zone_minutes.append({"zone": zone_name, "minutes": zone_min})

        zone_df = pd.DataFrame(zone_minutes)
        zone_df = zone_df[zone_df["minutes"] > 0]

        if not zone_df.empty:
            fig = go.Figure()
            for i, row in zone_df.iterrows():
                fig.add_trace(go.Bar(
                    y=[row["zone"]],
                    x=[row["minutes"]],
                    orientation="h",
                    marker_color=HR_ZONE_COLORS[i % len(HR_ZONE_COLORS)],
                    name=row["zone"],
                    text=f"{row['minutes']:.0f} min",
                    textposition="auto",
                    hovertemplate=f"{row['zone']}: %{{x:.0f}} min<extra></extra>",
                ))
            fig.update_layout(
                **PLOTLY_LAYOUT,
                height=350,
                showlegend=False,
                xaxis_title="Minutos",
                bargap=0.3,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos suficientes para zonas de FC.")

    # ── HR Trend ──
    with col_right:
        st.markdown("### 📈 Tendencia de FC Media")
        df_hr_sorted = df_hr.sort_values("date")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_hr_sorted["date"],
            y=df_hr_sorted["hr_avg"],
            mode="lines+markers",
            line=dict(color="#FF6B35", width=3),
            marker=dict(size=10, color="#FF6B35", line=dict(color="#FAFAFA", width=1)),
            name="FC Media",
            hovertemplate="Fecha: %{x|%d/%m/%Y}<br>FC: %{y} bpm<extra></extra>",
        ))
        # Area fill
        fig.add_trace(go.Scatter(
            x=df_hr_sorted["date"],
            y=df_hr_sorted["hr_avg"],
            fill="tozeroy",
            fillcolor="rgba(255,107,53,0.15)",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        ))
        fig.update_layout(
            **PLOTLY_LAYOUT,
            height=350,
            yaxis_title="FC (bpm)",
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    col_left2, col_right2 = st.columns(2)

    # ── Training Load (TRIMP) Timeline ──
    with col_left2:
        st.markdown("### 🏋️ Carga de Entrenamiento (TRIMP)")
        df_hr_sorted = df_hr.sort_values("date").copy()
        df_hr_sorted["trimp"] = df_hr_sorted.apply(
            lambda r: r["duration_min"] * (r["hr_avg"] / 190),
            axis=1,
        )

        fig = go.Figure()
        colors = [COLORS.get(t, "#FF6B35") for t in df_hr_sorted["type"]]
        fig.add_trace(go.Bar(
            x=df_hr_sorted["date"],
            y=df_hr_sorted["trimp"],
            marker_color=colors,
            text=df_hr_sorted["type"],
            hovertemplate="Fecha: %{x|%d/%m/%Y}<br>TRIMP: %{y:.1f}<br>%{text}<extra></extra>",
        ))
        fig.update_layout(**PLOTLY_LAYOUT, height=350, yaxis_title="TRIMP", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # ── HR by Activity Type ──
    with col_right2:
        st.markdown("### 🆚 FC por Tipo de Actividad")
        fig = px.box(
            df_hr,
            x="type",
            y="hr_avg",
            color="type",
            color_discrete_map=COLORS,
            labels={"hr_avg": "FC Media (bpm)", "type": ""},
        )
        fig.update_layout(**PLOTLY_LAYOUT, height=350, showlegend=False)
        fig.update_traces(boxmean=True)
        st.plotly_chart(fig, use_container_width=True)


# ───────────────────────────── PAGE 3: ANÁLISIS DE NATACIÓN ──────────────────

def render_swimming(df: pd.DataFrame):
    st.markdown("# 🏊 Análisis de Natación")
    st.markdown("Estadísticas específicas de tus sesiones en el agua")
    st.markdown("")

    df_swim = df[df["type"] == "Natación"].copy()
    if df_swim.empty:
        st.warning("No hay actividades de natación registradas.")
        return

    # ── KPIs ──
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🏊 Sesiones", len(df_swim))
    with col2:
        st.metric("📏 Metros Totales", f"{df_swim['distance_m'].sum():,.0f} m")
    with col3:
        valid_pace = df_swim["pace_100m_sec"].dropna()
        best_pace = valid_pace.min() if not valid_pace.empty else 0
        st.metric("🏆 Mejor Ritmo", format_pace_100m(best_pace) if best_pace > 0 else "—")
    with col4:
        avg_dist = df_swim["distance_m"].mean()
        st.metric("📊 Distancia Media", f"{avg_dist:,.0f} m")

    st.markdown("")

    col_left, col_right = st.columns(2)

    # ── Style distribution ──
    with col_left:
        st.markdown("### 🎨 Distribución por Estilo")
        style_counts = df_swim["swim_style"].value_counts().reset_index()
        style_counts.columns = ["style", "count"]

        style_colors = ["#4ECDC4", "#00D4AA", "#2ECC71", "#45B7D1"]
        fig = px.pie(
            style_counts,
            values="count",
            names="style",
            color_discrete_sequence=style_colors,
            hole=0.5,
        )
        fig.update_traces(
            textposition="outside",
            textinfo="label+percent",
            textfont_size=13,
        )
        fig.update_layout(**PLOTLY_LAYOUT, height=350, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # ── Pace trend ──
    with col_right:
        st.markdown("### 📈 Tendencia de Ritmo /100m")
        df_swim_sorted = df_swim.sort_values("date")
        valid = df_swim_sorted.dropna(subset=["pace_100m_sec"])

        if not valid.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=valid["date"],
                y=valid["pace_100m_sec"],
                mode="lines+markers",
                line=dict(color="#4ECDC4", width=3),
                marker=dict(
                    size=12,
                    color="#4ECDC4",
                    line=dict(color="#FAFAFA", width=1),
                    symbol="circle",
                ),
                hovertemplate=(
                    "Fecha: %{x|%d/%m/%Y}<br>"
                    "Ritmo: %{y:.0f}s /100m<br>"
                    "<extra></extra>"
                ),
            ))
            fig.add_trace(go.Scatter(
                x=valid["date"],
                y=valid["pace_100m_sec"],
                fill="tozeroy",
                fillcolor="rgba(78,205,196,0.12)",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip",
            ))
            # Add trend line
            if len(valid) > 1:
                z = np.polyfit(range(len(valid)), valid["pace_100m_sec"].values, 1)
                p = np.poly1d(z)
                fig.add_trace(go.Scatter(
                    x=valid["date"],
                    y=p(range(len(valid))),
                    mode="lines",
                    line=dict(color="#FF6B35", width=2, dash="dash"),
                    name="Tendencia",
                    hoverinfo="skip",
                ))
            fig.update_layout(
                **PLOTLY_LAYOUT,
                height=350,
                yaxis_title="Segundos /100m",
                showlegend=True,
            )
            # Invert y-axis (lower is better)
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos de ritmo/100m disponibles.")

    st.markdown("---")

    # ── Distance per session (bar) ──
    col_left2, col_right2 = st.columns(2)

    with col_left2:
        st.markdown("### 📊 Distancia por Sesión")
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df_swim_sorted["date"].dt.strftime("%d/%m"),
            y=df_swim_sorted["distance_m"],
            marker=dict(
                color=df_swim_sorted["distance_m"],
                colorscale=[[0, "#1A1F2E"], [0.5, "#4ECDC4"], [1, "#00D4AA"]],
                line=dict(width=0),
            ),
            text=df_swim_sorted["distance_m"].apply(lambda x: f"{x:,.0f}m"),
            textposition="outside",
            hovertemplate="Fecha: %{x}<br>Distancia: %{y:,.0f} m<extra></extra>",
        ))
        fig.update_layout(**PLOTLY_LAYOUT, height=350, yaxis_title="Metros", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # ── Swimming detail table ──
    with col_right2:
        st.markdown("### 📋 Detalle de Sesiones")
        display_swim = df_swim[["date", "name", "distance_m", "duration_min", "swim_style", "pace_100m_sec"]].copy()
        display_swim["date"] = display_swim["date"].dt.strftime("%d/%m/%Y")
        display_swim["duration_min"] = display_swim["duration_min"].apply(format_duration)
        display_swim["pace_100m_sec"] = display_swim["pace_100m_sec"].apply(
            lambda x: format_pace_100m(x) if pd.notna(x) else "—"
        )
        display_swim.columns = ["Fecha", "Nombre", "Metros", "Duración", "Estilo", "Ritmo /100m"]
        st.dataframe(
            display_swim,
            use_container_width=True,
            hide_index=True,
            height=350,
        )


# ───────────────────────────── PAGE 4: GESTIÓN DE DATOS ──────────────────────

def render_file_manager():
    st.markdown("# 📂 Gestión de Datos")
    st.markdown("Visualiza, filtra y elimina actividades de tu dataset")
    st.markdown("")

    df = _build_full_dataset()

    if df.empty:
        st.warning("No hay actividades en el dataset.")
        return

    # ── KPIs ──
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📋 Actividades Totales", len(df))
    with col2:
        mock_count = len(df[df["_source"] == "🎲 Mock"])
        st.metric("🎲 Datos Mock", mock_count)
    with col3:
        gpx_count = len(df[df["_source"] == "📍 GPX"])
        st.metric("📍 Archivos GPX", gpx_count)
    with col4:
        csv_count = len(df[df["_source"] == "📄 CSV"])
        st.metric("📄 Archivos CSV", csv_count)

    st.markdown("")

    # ── Filters ──
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        type_filter = st.multiselect(
            "🏃 Filtrar por Tipo",
            options=sorted(df["type"].unique()),
            default=sorted(df["type"].unique()),
            key="fm_type_filter",
        )
    with col_f2:
        source_filter = st.multiselect(
            "📁 Filtrar por Fuente",
            options=sorted(df["_source"].unique()),
            default=sorted(df["_source"].unique()),
            key="fm_source_filter",
        )
    with col_f3:
        sort_order = st.selectbox(
            "🔃 Ordenar por",
            ["Fecha (reciente)", "Fecha (antiguo)", "Distancia ↓", "Duración ↓"],
            key="fm_sort",
        )

    # Apply filters
    filtered = df[
        (df["type"].isin(type_filter)) & (df["_source"].isin(source_filter))
    ].copy()

    # Apply sort
    if sort_order == "Fecha (reciente)":
        filtered = filtered.sort_values("date", ascending=False)
    elif sort_order == "Fecha (antiguo)":
        filtered = filtered.sort_values("date", ascending=True)
    elif sort_order == "Distancia ↓":
        filtered = filtered.sort_values("distance_km", ascending=False)
    elif sort_order == "Duración ↓":
        filtered = filtered.sort_values("duration_min", ascending=False)

    st.markdown(f"**Mostrando {len(filtered)} de {len(df)} actividades**")
    st.markdown("")

    # ── Bulk actions ──
    col_bulk1, col_bulk2, col_bulk3, _spacer = st.columns([1, 1, 1, 3])
    with col_bulk1:
        if st.button("🗑️ Ocultar todos los Mock", key="hide_mock", use_container_width=True):
            mock_ids = set(df[df["_source"] == "🎲 Mock"]["_id"].tolist())
            st.session_state.deleted_ids = st.session_state.get("deleted_ids", set()) | mock_ids
            st.rerun()
    with col_bulk2:
        if st.button("🗑️ Ocultar GPX", key="hide_gpx", use_container_width=True):
            gpx_ids = set(df[df["_source"] == "📍 GPX"]["_id"].tolist())
            st.session_state.deleted_ids = st.session_state.get("deleted_ids", set()) | gpx_ids
            st.rerun()
    with col_bulk3:
        deleted_count = len(st.session_state.get("deleted_ids", set()))
        if deleted_count > 0:
            if st.button(f"♻️ Restaurar todo ({deleted_count})", key="restore_all", use_container_width=True):
                st.session_state.deleted_ids = set()
                st.rerun()

    st.markdown("---")

    # ── Activity cards / table ──
    if filtered.empty:
        st.info("No hay actividades que coincidan con los filtros.")
        return

    # Type emoji mapping
    type_emoji = {"Ciclismo": "🚴", "Carrera": "🏃", "Natación": "🏊"}
    source_colors = {"🎲 Mock": "#8892A0", "📍 GPX": "#00D4AA", "📄 CSV": "#4ECDC4"}

    for idx, row in filtered.iterrows():
        emoji = type_emoji.get(row["type"], "🏋️")
        date_str = row["date"].strftime("%d/%m/%Y")
        dur_str = format_duration(row["duration_min"])
        src_color = source_colors.get(row["_source"], "#8892A0")
        type_color = COLORS.get(row["type"], "#FF6B35")

        col_info, col_stats, col_action = st.columns([3, 4, 1])

        with col_info:
            st.markdown(
                f"<div style='padding:4px 0;'>"
                f"<span style='font-size:1.3rem;'>{emoji}</span> "
                f"<strong style='font-size:1.05rem;'>{row['name']}</strong>"
                f"<br>"
                f"<span style='color:#8892A0;font-size:0.85rem;'>📅 {date_str}</span>"
                f"&nbsp;&nbsp;"
                f"<span style='background:{type_color};color:#000;padding:2px 8px;border-radius:10px;font-size:0.75rem;font-weight:600;'>{row['type']}</span>"
                f"&nbsp;"
                f"<span style='background:{src_color};color:#000;padding:2px 8px;border-radius:10px;font-size:0.75rem;font-weight:600;'>{row['_source']}</span>"
                f"</div>",
                unsafe_allow_html=True,
            )

        with col_stats:
            stats_parts = [f"📏 {row['distance_km']:.1f} km", f"⏱️ {dur_str}"]
            if row["elevation_gain"] and row["elevation_gain"] > 0:
                stats_parts.append(f"⛰️ {row['elevation_gain']:.0f} m")
            if pd.notna(row.get("hr_avg")):
                stats_parts.append(f"❤️ {row['hr_avg']:.0f} bpm")
            if pd.notna(row.get("pace_min_km")) and row["type"] == "Carrera":
                stats_parts.append(f"👟 {format_pace(row['pace_min_km'])}")
            if pd.notna(row.get("speed_kmh")) and row["type"] == "Ciclismo":
                stats_parts.append(f"💨 {row['speed_kmh']:.1f} km/h")
            if pd.notna(row.get("swim_style")) and row["type"] == "Natación":
                stats_parts.append(f"🏊 {row['swim_style']}")
            if pd.notna(row.get("pace_100m_sec")) and row["type"] == "Natación":
                stats_parts.append(f"⏱️ {format_pace_100m(row['pace_100m_sec'])}")
            st.markdown(
                f"<div style='padding:8px 0;color:#FAFAFA;font-size:0.9rem;'>{'&nbsp;&nbsp;|&nbsp;&nbsp;'.join(stats_parts)}</div>",
                unsafe_allow_html=True,
            )

        with col_action:
            if st.button("🗑️", key=f"del_{row['_id']}", help=f"Eliminar {row['name']}"):
                st.session_state.deleted_ids = st.session_state.get("deleted_ids", set()) | {row["_id"]}
                st.rerun()

        st.markdown(
            "<hr style='margin:4px 0;border-color:rgba(255,255,255,0.04);'>",
            unsafe_allow_html=True,
        )


# ───────────────────────────── MAIN ─────────────────────────────

def main():
    # Initialize session state
    if "gpx_data" not in st.session_state:
        st.session_state.gpx_data = pd.DataFrame()
    if "csv_data" not in st.session_state:
        st.session_state.csv_data = pd.DataFrame()
    if "deleted_ids" not in st.session_state:
        st.session_state.deleted_ids = set()

    page = render_sidebar()

    if page == "📂 Gestión de Datos":
        render_file_manager()
    else:
        df = get_combined_data()
        if page == "🏠 Vista General":
            render_overview(df)
        elif page == "❤️ Análisis de Esfuerzo":
            render_effort(df)
        elif page == "🏊 Análisis de Natación":
            render_swimming(df)


if __name__ == "__main__":
    main()
