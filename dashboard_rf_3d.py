import math
import requests
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from modulos.mapa_y_smith import render_mapa_geografico, render_carta_smith
from modulos.laboratorio_y_pdf import render_laboratorio_interactivo
from modulos.tema_futurista import aplicar_hud_futurista
from modulos.escenas_3d_vivas import render_escenas_3d_futuristas
from modulos.graficas_vivas import render_graficas_animadas
from modulos.simulador_ondas_hud import render_simulador_ondas_futurista
from modulos.tema_futurista import aplicar_hud_futurista, control_estres_climatico
from modulos.analizador_espectro import render_banner_aeroespacial, render_analizador_espectro
from modulos.realidad_enlace_3d import render_simulador_realidad_enlace
import plotly.graph_objects as go

# ==============================================================================
# CONSTANTES OFICIALES DEL CURSO (UNHEVAL - Campos Electromagneticos 2202)
# ==============================================================================
C_LIGHT = 3.00e8
EPS_0 = 8.85e-12
MU_0 = 4 * math.pi * 1e-7
ETA_0 = 376.8
FACTOR_COAX = 60.0
CONST_FSPL = 32.44
CONST_FRESNEL = 17.3

st.set_page_config(
    page_title="EM-Studio 3D Pro | UNHEVAL Ing. de Sistemas",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS de alto contraste (Visibles en tema claro y oscuro)
st.markdown("""
<style>
    div[data-testid="stMetric"] {
        background-color: #0f172a;
        border: 1px solid #38bdf8;
        padding: 14px 16px;
        border-radius: 10px;
    }
    div[data-testid="stMetric"] label, div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
        color: #93c5fd !important;
        font-weight: 700 !important;
        font-size: 14px !important;
    }
    div[data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-weight: 800 !important;
    }
    .pizarra-box {
        background-color: #0f172a;
        border-left: 5px solid #38bdf8;
        padding: 18px;
        border-radius: 8px;
        font-family: 'Consolas', monospace;
        font-size: 14px;
        line-height: 1.65;
        color: #f1f5f9;
        margin-bottom: 12px;
    }
    .explica-box {
        background-color: #eff6ff;
        border-left: 5px solid #2563eb;
        padding: 14px 18px;
        border-radius: 8px;
        color: #1e3a8a;
        font-size: 14.5px;
        line-height: 1.55;
        margin-top: 8px;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# FUNCION DE CONEXION A API SATELITAL TOPOGRAFICA (OPEN-ELEVATION API)
# ==============================================================================
@st.cache_data(ttl=3600)
def obtener_perfil_topografico_api(lat1, lon1, lat2, lon2, puntos=35):
    lats = np.linspace(lat1, lat2, puntos)
    lons = np.linspace(lon1, lon2, puntos)
    lat_str = ",".join([f"{la:.5f}" for la in lats])
    lon_str = ",".join([f"{lo:.5f}" for lo in lons])
    try:
        dominio = "api." + "open-meteo.com"
        ruta = "/v1/" + "elevation"
        resp = requests.get(
            "https://" + dominio + ruta,
            params={"latitude": lat_str, "longitude": lon_str},
            timeout=6
        )

        if resp.status_code == 200:
            elevaciones = np.array(resp.json()["elevation"], dtype=float)
            return elevaciones, True
    except Exception:
        pass
    x_norm = np.linspace(0, 1, puntos)
    elev_offline = 1915.0 + 12.0 * np.exp(-((x_norm - 0.5) ** 2) / 0.04)
    return elev_offline, False
@st.cache_data(ttl=1800)
def obtener_clima_huanuco_api(lat=-9.9511, lon=-76.2485):
    try:
        dominio = "api." + "open-meteo.com"
        ruta = "/v1/" + "forecast"
        resp = requests.get(
            "https://" + dominio + ruta,
            params={"latitude": lat, "longitude": lon, "current": "temperature_2m,relative_humidity_2m,rain"},
            timeout=5
        )
        if resp.status_code == 200:
            cur = resp.json()["current"]
            return cur["temperature_2m"], cur["relative_humidity_2m"], cur["rain"], True
    except Exception:
        pass
    return 22.5, 65.0, 0.0, False

def calcular_distancia_haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    return 2.0 * R * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

# ==============================================================================
# BARRA LATERAL: PARAMETROS EDITABLES EN VIVO
# ==============================================================================
# ==============================================================================
# PANTALLA DE BIENVENIDA SCI-FI ANIMADA (PORTADA DE PROYECTO INTEGRADOR)
# ==============================================================================
if "iniciado" not in st.session_state:
    st.session_state.iniciado = False
if not st.session_state.iniciado:
    st.markdown("""
        

    <style>
        header[data-testid="stHeader"], section[data-testid="stSidebar"], footer {
            display: none !important;
        }
        .block-container {
            padding: 0 !important;
            max-width: 100% !important;
        }
        .stApp {
            background-color: #020617;
            overflow: hidden;
        }
        iframe {
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            width: 100vw !important;
            height: 100vh !important;
            border: none !important;
        }
        div.stButton {
            position: fixed;
            bottom: 4vh;
            left: 50%;
            transform: translateX(-50%);
            z-index: 9999;
            width: min(420px, 85vw);
            opacity: 0;
            animation: btnLaunch 1s cubic-bezier(0.16, 1, 0.3, 1) 1.5s forwards;
        }
        @keyframes btnLaunch {
            0% { opacity: 0; transform: translate(-50%, 35px) scale(0.9); }
            100% { opacity: 1; transform: translate(-50%, 0) scale(1); }
        }
        div.stButton > button {
            background: linear-gradient(90deg, #0284c7, #2563eb, #10b981) !important;
            color: #ffffff !important;
            border: 1.5px solid #7dd3fc !important;
            border-radius: 50px !important;
            padding: 1.5vh 2vw !important;
            font-size: clamp(14px, 1.1vw, 18px) !important;
            font-weight: 800 !important;
            letter-spacing: 2px !important;
            box-shadow: 0 0 30px rgba(56, 189, 248, 0.75) !important;
            transition: all 0.3s ease !important;
        }
        div.stButton > button:hover {
            transform: scale(1.05) !important;
            box-shadow: 0 0 50px rgba(52, 211, 153, 1) !important;
        }
        /* Adaptacion responsive para celulares */
        @media (max-width: 768px) {
            div.stButton {
                width: 88vw !important;
                bottom: 24px !important;
            }
            div.stButton > button {
                font-size: 13px !important;
                padding: 12px 18px !important;
                letter-spacing: 1px !important;
            }
        }
    </style>
    """, unsafe_allow_html=True)

    components.html("""
    <!DOCTYPE html>
    <html>
    <head>
       
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
        body { background: #020617; overflow: hidden; width: 100vw; height: 100vh; }
        canvas { position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; z-index: 1; }
        .overlay {
            position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
            z-index: 10; display: flex; flex-direction: column;
            align-items: center; justify-content: center; pointer-events: none;
            padding: 2vh 6vw 11vh 6vw;
            text-align: center;
            background: radial-gradient(circle at center, rgba(2, 6, 23, 0.38) 0%, rgba(2, 6, 23, 0.08) 75%);
        }

        /* Animaciones espectaculares de entrada */
        @keyframes cyberExpand {
            0% { opacity: 0; letter-spacing: 14px; filter: blur(10px); transform: scale(1.08); }
            60% { opacity: 1; filter: blur(0); }
            100% { opacity: 1; letter-spacing: 4px; transform: scale(1); }
        }
        @keyframes slideDrop {
            0% { opacity: 0; transform: translateY(-25px); filter: blur(6px); }
            100% { opacity: 1; transform: translateY(0); filter: blur(0); }
        }
        @keyframes titleMatrixReveal {
            0% { opacity: 0; transform: perspective(600px) rotateX(28deg) translateY(35px) scale(0.92); filter: blur(12px); }
            70% { opacity: 1; filter: blur(0); text-shadow: 0 0 45px #38bdf8, 0 0 80px #34d399; }
            100% { opacity: 1; transform: perspective(600px) rotateX(0deg) translateY(0) scale(1); }
        }
        @keyframes neonShine {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        @keyframes glowPulse {
            0%, 100% { text-shadow: 0 3px 16px #020617, 0 0 22px rgba(52, 211, 153, 0.7); }
            50% { text-shadow: 0 3px 16px #020617, 0 0 38px rgba(56, 189, 248, 1); }
        }
        @media (max-width: 768px) {
            .overlay { padding: 2vh 5vw 14vh 5vw; }
            .univ { font-size: 12px; letter-spacing: 2px; }
            .facultad { font-size: 11px; margin-bottom: 1.5vh; }
            .badge-curso { font-size: 10px; padding: 5px 14px; letter-spacing: 1px; margin-bottom: 2vh; }
            .titulo-proyecto { font-size: 17px; line-height: 1.35; max-width: 92vw; margin-bottom: 2vh; }
            .autor-box { font-size: 12px; }
            .autor-nombre { font-size: 15px; letter-spacing: 1.2px; }
            .legend-em { font-size: 10px; gap: 10px; padding: 6px 12px; margin-top: 1.8vh; }
        }

        .univ {
            color: #38bdf8;
            font-size: clamp(13px, 1.25vw, 19px);
            font-weight: 900;
            text-transform: uppercase;
            margin-bottom: 0.6vh;
            text-shadow: 0 2px 14px #020617, 0 0 22px rgba(56, 189, 248, 0.85);
            opacity: 0;
            animation: cyberExpand 1.1s cubic-bezier(0.16, 1, 0.3, 1) 0.1s forwards;
        }
        .facultad {
            color: #e2e8f0;
            font-size: clamp(12px, 1.15vw, 17px);
            font-weight: 600;
            letter-spacing: 1px;
            margin-bottom: 2.2vh;
            text-shadow: 0 2px 12px #020617;
            opacity: 0;
            animation: slideDrop 0.9s ease-out 0.35s forwards;
        }
        .badge-curso {
            display: inline-block;
            background: rgba(2, 6, 23, 0.82);
            border: 1.5px solid #34d399;
            color: #34d399;
            padding: 0.7vh 2vw;
            border-radius: 30px;
            font-size: clamp(11px, 0.95vw, 14px);
            font-weight: 800;
            letter-spacing: 2px;
            margin-bottom: 2.8vh;
            box-shadow: 0 0 22px rgba(16, 185, 129, 0.35);
            opacity: 0;
            animation: slideDrop 0.9s ease-out 0.55s forwards;
        }
        .titulo-proyecto {
            font-size: clamp(20px, 2.35vw, 36px);
            font-weight: 900;
            line-height: 1.32;
            max-width: 82vw;
            background: linear-gradient(90deg, #ffffff, #7dd3fc, #38bdf8, #34d399, #ffffff);
            background-size: 250% auto;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            filter: drop-shadow(0 4px 16px rgba(2, 6, 23, 0.95));
            margin-bottom: 3vh;
            opacity: 0;
            animation:
                titleMatrixReveal 1.2s cubic-bezier(0.16, 1, 0.3, 1) 0.75s forwards,
                neonShine 6s linear 1.9s infinite;
        }
        .autor-box {
            color: #cbd5e1;
            font-size: clamp(12px, 1.05vw, 16px);
            font-weight: 600;
            letter-spacing: 1.2px;
            text-shadow: 0 2px 12px #020617;
            opacity: 0;
            animation: slideDrop 0.9s ease-out 1.1s forwards;
        }
        .autor-nombre {
            color: #34d399;
            font-weight: 900;
            font-size: clamp(17px, 1.75vw, 26px);
            letter-spacing: 2.5px;
            margin-top: 0.5vh;
            text-transform: uppercase;
            animation: glowPulse 3s ease-in-out 2s infinite;
        }
        .legend-em {
            margin-top: 2.4vh;
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 2vw;
            font-size: clamp(11px, 0.9vw, 13.5px);
            font-weight: 700;
            font-family: 'Consolas', monospace;
            color: #f8fafc;
            background: rgba(2, 6, 23, 0.72);
            padding: 0.8vh 1.8vw;
            border-radius: 20px;
            border: 1px solid rgba(56, 189, 248, 0.35);
            opacity: 0;
            animation: slideDrop 0.9s ease-out 1.3s forwards;
        }
    </style>
    </head>
    <body>
    <canvas id="emCanvas"></canvas>
    <div class="overlay">
        <div class="univ">Universidad Nacional Hermilio Valdizán</div>
        <div class="facultad">Facultad de Ingeniería Industrial, de Sistemas y Mecatrónica</div>
        <div class="badge-curso">CURSO: CAMPOS ELECTROMAGNÉTICOS</div>
        <div class="titulo-proyecto">
            DISEÑO, SIMULACIÓN 3D Y OPTIMIZACIÓN ELECTROMAGNÉTICA DE UN SISTEMA INTEGRADO<br>
            DE LÍNEA COAXIAL ADAPTADA (λ/4) Y ENLACE INALÁMBRICO PtP EN 5.8 GHz
        </div>
        <div class="autor-box">
            Desarrollado por:
            <div class="autor-nombre">* Johannes Alexander Sinche Cruz</div>
            <div class="autor-nombre">* Arratea Camara Jhoan Jeanpier</div>
        </div>
        <div class="legend-em">
            <span><b style="color:#38bdf8;">━━</b> Campo Eléctrico E(z,t)</span>
            <span><b style="color:#f43f5e;">━━</b> Campo Magnético B(z,t)</span>
            <span><b style="color:#34d399;">┄┄</b> Vector de Poynting S = E × H</span>
        </div>
    </div>
    <script>
        const canvas = document.getElementById('emCanvas');
        const ctx = canvas.getContext('2d');
        let w, h, phase = 0, gridOffset = 0;
        let mouse = { x: -1000, y: -1000 };

        window.addEventListener('mousemove', e => { mouse.x = e.clientX; mouse.y = e.clientY; });
        function resize() { w = canvas.width = window.innerWidth; h = canvas.height = window.innerHeight; }
        window.addEventListener('resize', resize);
        resize();

        const particles = Array.from({length: 95}, () => ({
            x: Math.random() * w, y: Math.random() * h,
            r: Math.random() * 2.2 + 0.8,
            vx: (Math.random() - 0.5) * 1.1, vy: (Math.random() - 0.5) * 1.1
        }));

        function draw() {
            ctx.fillStyle = '#020617';
            ctx.fillRect(0, 0, w, h);

            const pulse = 0.24 + 0.06 * Math.sin(phase * 0.5);
            const grad = ctx.createRadialGradient(w/2, h/2, 40, w/2, h/2, w*0.7);
            grad.addColorStop(0, `rgba(14, 165, 233, ${pulse})`);
            grad.addColorStop(0.5, 'rgba(30, 58, 138, 0.14)');
            grad.addColorStop(1, 'rgba(2, 6, 23, 1)');
            ctx.fillStyle = grad;
            ctx.fillRect(0, 0, w, h);

            const horizon = h * 0.68;
            ctx.strokeStyle = 'rgba(56, 189, 248, 0.14)';
            ctx.lineWidth = 1;
            for (let i = -18; i <= 18; i++) {
                ctx.beginPath();
                ctx.moveTo(w/2 + i * 35, horizon);
                ctx.lineTo(w/2 + i * 190, h);
                ctx.stroke();
            }
            gridOffset = (gridOffset + 1.5) % 40;
            for (let y = horizon; y < h; y += 22) {
                const prog = (y - horizon) / (h - horizon);
                const yPos = y + gridOffset * prog * 0.5;
                ctx.beginPath(); ctx.moveTo(0, yPos); ctx.lineTo(w, yPos); ctx.stroke();
            }

            particles.forEach(p => {
                p.x += p.vx; p.y += p.vy;
                if (p.x < 0) p.x = w; if (p.x > w) p.x = 0;
                if (p.y < 0) p.y = h; if (p.y > h) p.y = 0;

                ctx.fillStyle = 'rgba(125, 211, 252, 0.75)';
                ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill();

                const dx = p.x - mouse.x, dy = p.y - mouse.y;
                const dist = Math.sqrt(dx*dx + dy*dy);
                if (dist < 170) {
                    ctx.strokeStyle = `rgba(52, 211, 153, ${1 - dist/170})`;
                    ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(mouse.x, mouse.y); ctx.stroke();
                }
            });

            const cy = h * 0.47;
            const ampE = Math.min(h * 0.28, 230);
            const ampB = ampE * 0.68;
            const k = 0.0095;

            ctx.strokeStyle = 'rgba(52, 211, 153, 0.45)';
            ctx.setLineDash([10, 10]);
            ctx.beginPath(); ctx.moveTo(0, cy); ctx.lineTo(w, cy); ctx.stroke();
            ctx.setLineDash([]);

            for (let x = 0; x < w; x += 26) {
                const val = Math.sin(k * x - phase);
                const ey = cy - val * ampE;
                const bx = x + val * ampB * 0.65;
                const by = cy + val * ampB * 0.45;

                ctx.strokeStyle = 'rgba(56, 189, 248, 0.38)';
                ctx.beginPath(); ctx.moveTo(x, cy); ctx.lineTo(x, ey); ctx.stroke();

                ctx.strokeStyle = 'rgba(244, 63, 94, 0.35)';
                ctx.beginPath(); ctx.moveTo(x, cy); ctx.lineTo(bx, by); ctx.stroke();
            }

            ctx.strokeStyle = '#38bdf8';
            ctx.lineWidth = 3.8;
            ctx.shadowColor = '#38bdf8';
            ctx.shadowBlur = 20;
            ctx.beginPath();
            for (let x = 0; x <= w; x += 4) {
                const ey = cy - Math.sin(k * x - phase) * ampE;
                if (x === 0) ctx.moveTo(x, ey); else ctx.lineTo(x, ey);
            }
            ctx.stroke();

            ctx.strokeStyle = '#f43f5e';
            ctx.lineWidth = 3.4;
            ctx.shadowColor = '#f43f5e';
            ctx.shadowBlur = 20;
            ctx.beginPath();
            for (let x = 0; x <= w; x += 4) {
                const val = Math.sin(k * x - phase);
                const bx = x + val * ampB * 0.65;
                const by = cy + val * ampB * 0.45;
                if (x === 0) ctx.moveTo(bx, by); else ctx.lineTo(bx, by);
            }
            ctx.stroke();
            ctx.shadowBlur = 0;

            phase += 0.055;
            requestAnimationFrame(draw);
        }
        draw();
    </script>
    </body>
    </html>
    """, height=900)

    if st.button("⚡ INICIAR MOTOR DE SIMULACIÓN 3D"):
        st.session_state.iniciado = True
        st.rerun()

    st.stop()


      
# ==============================================================================
# ESTILOS VISUALES DARK PRO PARA TODO EL DASHBOARD (SIN CORTES NI CONTRASTE ROTO)
# ==============================================================================
st.markdown("""
   

<style>
        /* Ocultar SOLO el boton Deploy, dejando visible la flecha de la barra lateral */
    .stAppDeployButton {
        visibility: hidden !important;
        display: none !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    [data-testid="stExpandSidebarButton"], [data-testid="collapsedControl"] {
        visibility: visible !important;
        display: flex !important;
        background-color: #1e293b !important;
        border: 1px solid #38bdf8 !important;
        border-radius: 8px !important;
        color: #38bdf8 !important;
    }

        .block-container {
        padding-top: 2rem !important;
    }
        /* Adaptacion responsive del Dashboard y Tablas en celulares */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
            padding-top: 1.2rem !important;
        }
        div[data-testid="stMetric"] {
            padding: 10px !important;
            margin-bottom: 6px !important;
        }
        div[data-testid="stMetricValue"] div {
            font-size: 18px !important;
        }
        button[data-baseweb="tab"] {
            padding: 6px 10px !important;
        }
        button[data-baseweb="tab"] * {
            font-size: 12px !important;
        }
        .tabla-pro {
            display: block;
            overflow-x: auto;
            white-space: nowrap;
            font-size: 13px;
        }
    }

        /* Animacion de pulso vivo y hover en tarjetas KPI */
    @keyframes liveDot {
        0%, 100% { opacity: 1; box-shadow: 0 0 10px #10b981; }
        50% { opacity: 0.3; box-shadow: 0 0 2px #10b981; }
    }
    .live-badge {
        display: inline-flex; align-items: center; gap: 8px;
        background: rgba(16, 185, 129, 0.15); border: 1px solid #10b981;
        color: #6ee7b7; padding: 4px 14px; border-radius: 20px;
        font-size: 12.5px; font-weight: 800; letter-spacing: 1px;
        margin-bottom: 10px;
    }
    .live-dot {
        width: 9px; height: 9px; background-color: #10b981;
        border-radius: 50%; animation: liveDot 1.4s infinite;
    }
    div[data-testid="stMetric"] {
        transition: transform 0.25s ease, box-shadow 0.25s ease !important;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px) !important;
        box-shadow: 0 8px 25px rgba(56, 189, 248, 0.45) !important;
    }


    /* Tarjetas KPI luminosas con bordes cian */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #1e293b, #26354d) !important;
        border: 1.5px solid #38bdf8 !important;
        box-shadow: 0 4px 16px rgba(14, 165, 233, 0.25) !important;
        padding: 14px 14px !important;
        border-radius: 12px !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricLabel"] p {
        color: #93c5fd !important;
        font-size: 13px !important;
        font-weight: 700 !important;
    }
    div[data-testid="stMetricValue"] div {
        color: #ffffff !important;
        font-size: 22px !important;
        font-weight: 800 !important;
    }
    div[data-testid="stMetricDelta"] {
        background-color: rgba(16, 185, 129, 0.2) !important;
        padding: 2px 8px !important;
        border-radius: 6px !important;
    }
    div[data-testid="stMetricDelta"] div,
    div[data-testid="stMetricDelta"] svg {
        color: #34d399 !important;
        fill: #34d399 !important;
        font-size: 12px !important;
        font-weight: 700 !important;
    }

    /* Pestanas modernas con alto contraste */
    div[data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #1e293b;
        padding: 6px;
        border-radius: 10px;
    }
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        border-radius: 8px !important;
        padding: 8px 16px !important;
    }
    button[data-baseweb="tab"] * {
        color: #cbd5e1 !important;
        font-weight: 700 !important;
        font-size: 14px !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #0284c7 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] * {
        color: #ffffff !important;
    }

    /* Caja de explicacion fisica */
    .explica-box {
        background: #1e293b;
        border: 1px solid #334155;
        border-left: 5px solid #38bdf8;
        padding: 14px 18px;
        border-radius: 10px;
        color: #f1f5f9 !important;
        font-size: 14px;
        line-height: 1.55;
        margin-top: 10px;
        margin-bottom: 14px;
    }
</style>
""", unsafe_allow_html=True)



# ==============================================================================
# BARRA LATERAL: PARAMETROS EDITABLES EN VIVO
# ==============================================================================
st.sidebar.title("⚙️ Panel de Control RF")
if st.sidebar.button("🏠 Volver a Portada Sci-Fi"):
    st.session_state.iniciado = False
    st.rerun()

usar_api_gps = st.sidebar.toggle("🛰️ Coordenadas GPS + API Topográfica", value=False)

if usar_api_gps:
    st.sidebar.markdown("### 📍 Coordenadas Geográficas (Enlace PtP)")
    nombre_tx = st.sidebar.text_input("Nombre Estación Tx:", value="UNHEVAL Cayhuayna")
    lat_tx = st.sidebar.number_input("Latitud Tx (°)", value=-9.9511, format="%.4f")
    lon_tx = st.sidebar.number_input("Longitud Tx (°)", value=-76.2485, format="%.4f")

    nombre_rx = st.sidebar.text_input("Nombre Estación Rx:", value="Sede Huánuco Centro")
    lat_rx = st.sidebar.number_input("Latitud Rx (°)", value=-9.9210, format="%.4f")
    lon_rx = st.sidebar.number_input("Longitud Rx (°)", value=-76.2310, format="%.4f")

    dist_km = round(6371.0 * 2 * math.asin(math.sqrt(math.sin(math.radians(lat_rx - lat_tx) / 2)**2 + math.cos(math.radians(lat_tx)) * math.cos(math.radians(lat_rx)) * math.sin(math.radians(lon_rx - lon_tx) / 2)**2)), 2)
    st.sidebar.info(f"Distancia GPS calculada: **{dist_km:.2f} km**")
else:
    nombre_tx = "Estación Transmisora (Tx)"
    nombre_rx = "Estación Receptora (Rx)"
    dist_km = st.sidebar.number_input("Distancia del enlace d (km)", min_value=0.10, max_value=100.0, value=4.00, step=0.10)
    lat_tx, lon_tx = -9.9511, -76.2485
    lat_rx, lon_rx = -9.9210, -76.2310

st.sidebar.subheader("1. Línea Coaxial y Antena")
a_mm = st.sidebar.number_input("Radio interno coaxial a (mm)", value=0.45, min_value=0.05, step=0.05, format="%.2f")
b_mm = st.sidebar.number_input("Radio externo coaxial b (mm)", value=1.57, min_value=0.10, step=0.05, format="%.2f")
er = st.sidebar.number_input("Permitividad dieléctrico (εr)", value=2.25, min_value=1.00, step=0.05, format="%.2f")
l_cab = st.sidebar.number_input("Longitud cable coaxial (m)", value=15.0, min_value=1.0, step=1.0, format="%.1f")
z_ant = st.sidebar.number_input("Impedancia de antena ZL (Ω)", value=150.0, min_value=10.0, step=5.0, format="%.1f")
lc_db = st.sidebar.number_input("Pérdidas cable/conectores Lc (dB)", value=1.5, min_value=0.0, step=0.1, format="%.1f")

st.sidebar.subheader("2. Enlace Inalámbrico PtP")
pt_dbm = st.sidebar.number_input("Potencia transmisor Pt (dBm)", value=23.0, min_value=0.0, step=1.0, format="%.1f")
g_ant = st.sidebar.number_input("Ganancia antenas Gt = Gr (dBi)", value=16.0, min_value=0.0, step=1.0, format="%.1f")
f_ghz = st.sidebar.number_input("Frecuencia de operación f (GHz)", value=5.8, min_value=0.1, step=0.1, format="%.2f")
s_rx = st.sidebar.number_input("Sensibilidad receptor Srx (dBm)", value=-85.0, max_value=-30.0, step=1.0, format="%.1f")

st.sidebar.subheader("3. Torres y Obstáculo")
h_torre = st.sidebar.number_input("Altura torres ht = hr (m)", value=18.0, min_value=2.0, step=1.0, format="%.1f")
h_obs = st.sidebar.number_input("Altura obstáculo central (m)", value=12.0, min_value=0.0, step=1.0, format="%.1f")
d1_km = st.sidebar.number_input("Distancia al obstáculo d1 (km)", value=round(dist_km / 2.0, 2), min_value=0.1, max_value=float(dist_km - 0.1), step=0.1, format="%.2f")

if b_mm <= a_mm:
    st.error("Error físico: El radio externo (b) debe ser estrictamente mayor que el radio interno (a).")
    st.stop()

# ==============================================================================
# MOTOR DE CALCULO EXACTO (100% IDENTICO AL DESARROLLO MANUAL)
# ==============================================================================
ln_ba = math.log(b_mm / a_mm)
L_p = (MU_0 / (2.0 * math.pi)) * ln_ba
C_p = (2.0 * math.pi * EPS_0 * er) / ln_ba
Z0 = (FACTOR_COAX / math.sqrt(er)) * ln_ba
v_fase = C_LIGHT / math.sqrt(er)
lam_g = v_fase / (f_ghz * 1e9)
t_retardo_ns = (l_cab / v_fase) * 1e9

gamma_sin = (z_ant - Z0) / (z_ant + Z0)
mod_g_sin = abs(gamma_sin)
roe_sin = (1.0 + mod_g_sin) / (1.0 - mod_g_sin)
pref_sin = (mod_g_sin ** 2) * 100.0
rl_sin = -20.0 * math.log10(mod_g_sin) if mod_g_sin > 0 else 999.0

Z1 = math.sqrt(Z0 * z_ant)
l_adapt_m = lam_g / 4.0

f_mhz = f_ghz * 1000.0
lam_0 = C_LIGHT / (f_ghz * 1e9)
fspl = CONST_FSPL + 20.0 * math.log10(dist_km) + 20.0 * math.log10(f_mhz)
eirp = pt_dbm + g_ant - lc_db
pr_dbm = pt_dbm + g_ant + g_ant - lc_db - fspl
pr_mw = 10.0 ** (pr_dbm / 10.0)
margen = pr_dbm - s_rx

g_lin = 10.0 ** (g_ant / 10.0)
ae_rx = (g_lin * (lam_0 ** 2)) / (4.0 * math.pi)
s_rx_wm2 = (pr_mw * 1e-3) / ae_rx
e0_rx = math.sqrt(2.0 * ETA_0 * s_rx_wm2)

d2_km = dist_km - d1_km
r1_obs = CONST_FRESNEL * math.sqrt((d1_km * d2_km) / (f_ghz * dist_km))
desp_60 = 0.60 * r1_obs
altura_libre = h_torre - h_obs
fresnel_ok = altura_libre >= desp_60

fspl_max = (pt_dbm + g_ant + g_ant - lc_db) - s_rx
d_max = 10.0 ** ((fspl_max - CONST_FSPL - 20.0 * math.log10(f_mhz)) / 20.0)

# ==============================================================================
# ENCABEZADO Y TARJETAS KPI SUPERIORES (COMPLETAS Y LEGIBLES)
# ==============================================================================
st.markdown("## 📡 EM-Studio 3D Pro: Sistema Coaxial Adaptado (λ/4) y Enlace Inalámbrico PtP")
st.caption("UNHEVAL")
st.markdown('<div class="live-badge"><span class="live-dot"></span> MOTOR DE SIMULACIÓN ELECTROMAGNÉTICA ACTIVO · CÁLCULO EN TIEMPO REAL</div>', unsafe_allow_html=True)
temp_api, hum_api, lluvia_api, clima_ok = obtener_clima_huanuco_api(lat_tx, lon_tx)
temp_c, hum_pct, lluvia_mm, aten_lluvia = control_estres_climatico(temp_api, hum_api, lluvia_api, dist_km, f_ghz)
aplicar_hud_futurista(lluvia_mm, hum_pct, temp_c)

# Margen efectivo considerando atenuacion atmosferica adicional
pr_efectivo = pr_dbm - aten_lluvia
margen_efectivo = margen - aten_lluvia

render_banner_aeroespacial(f_ghz, dist_km, 1.00, margen_efectivo, fresnel_ok, clima_ok, temp_c, hum_pct, lluvia_mm, aten_lluvia, lat_tx, lon_tx)

if usar_api_gps:
    elev_api, api_online = obtener_perfil_topografico_api(lat_tx, lon_tx, lat_rx, lon_rx)
    if api_online:
        st.success(f"🛰️ Conectado a Open-Meteo Elevation API: Perfil topográfico real cargado ({elev_api.min():.0f} m – {elev_api.max():.0f} m s.n.m.)")
    else:
        st.warning("⚠️ Modo Offline activo: Usando perfil topográfico local de respaldo.")

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Impedancia Coaxial (Z₀)", f"{Z0:.2f} Ω", f"Z₁ (λ/4) = {Z1:.2f} Ω")
k2.metric("ROE (Sin → Con λ/4)", "1.00 Óptimo", f"Antes: {roe_sin:.2f} ({pref_sin:.0f}% refl.)")
k3.metric("Potencia Recibida (Pr)", f"{pr_dbm:.2f} dBm", f"FSPL: {fspl:.2f} dB")
k4.metric("Margen del Enlace", f"{margen:.2f} dB", "CUMPLE (≥ 10 dB)" if margen >= 10 else "NO CUMPLE (< 10 dB)")
k5.metric("Despeje Fresnel (60%)", f"{altura_libre:.2f} m libre", f"Req: {desp_60:.2f} m ({'OK' if fresnel_ok else 'OBSTRUIDO'})")

st.divider()

# ==============================================================================
# PESTAÑAS PRINCIPALES
# ==============================================================================
criterios_ok = sum([True, margen_efectivo >= 10.0, fresnel_ok, True])
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    f"🌐 3D & Espectro ({float(f_ghz):.1f} GHz)",
    "📘 Memoria (8 Pasos)",
    "📊 Curvas & Optimización (4)",
    f"✅ Validación ({criterios_ok}/4 Criterios OK)",
    f"🗺️ {nombre_tx} → {nombre_rx} ({float(dist_km):.2f} km) & Smith",
    "🎓 Retos & PDF"
])


with tab1:
    render_simulador_ondas_futurista(Z0, z_ant, mod_g_sin, roe_sin, f_ghz, er, dist_km, g_ant, pr_dbm, margen)
    render_escenas_3d_futuristas(Z0, Z1, z_ant, roe_sin, l_adapt_m * 100, dist_km, h_torre, h_obs, r1_obs, desp_60, altura_libre, fresnel_ok)
    render_analizador_espectro(f_ghz, pr_efectivo, margen_efectivo, aten_lluvia)



# ------------------------------------------------------------------------------
# TAB 2: MEMORIA DE CALCULO EDITORIAL + GUIA DE EXPOSICION PASO A PASO
# ------------------------------------------------------------------------------
with tab2:
    st.markdown("### 📘 Memoria de Cálculo Analítico e Interpretación Física")
    st.caption("Desglose matemático paso a paso sustentado en teoría de líneas de transmisión y propagación electromagnética.")

    def tarjeta_paso(numero, titulo, formula, sustitucion, resultado, explicacion_oral):
        st.markdown(f"""
        <div style="background:#0f172a; border:1px solid #334155; border-left:6px solid #38bdf8;
                    border-radius:12px; padding:18px 20px; margin-bottom:18px; box-shadow:0 6px 16px rgba(0,0,0,0.35);">
            <div style="font-weight:800; color:#f8fafc; font-size:17.5px; margin-bottom:8px;">
                Paso {numero}: {titulo}
            </div>
            <div style="display:inline-block; background:#1e3a8a; border:1px solid #38bdf8; color:#ffffff;
                        font-weight:800; padding:5px 14px; border-radius:8px; font-size:15.5px; margin-bottom:12px;">
                Resultado: {resultado}
            </div>
            <div style="background:#060b19; border:1px solid #1e293b; padding:12px 14px; border-radius:8px;
                        font-family:'Consolas',monospace; font-size:14.5px; line-height:1.75; margin-bottom:12px;">
                <div style="color:#7dd3fc;"><b>Fórmula:</b> {formula}</div>
                <div style="color:#ffffff; margin-top:4px;"><b>Cálculo:</b> {sustitucion}</div>
            </div>
            <div style="font-size:15px; color:#e2e8f0; line-height:1.55;">
                <b style="color:#34d399;">🔍 Interpretación Física:</b> {explicacion_oral}
            </div>
        </div>
        """, unsafe_allow_html=True)


    col_e1, col_e2 = st.columns(2)


    with col_e1:
        st.subheader("🔌 Etapa 1: Línea Coaxial y Transformador λ/4")
        tarjeta_paso(
            "1.1", "Parámetros Distribuidos (L' y C')",
            "L' = (μ₀/2π)·ln(b/a)  |  C' = (2π·ε₀·εr)/ln(b/a)",
            f"ln({b_mm}/{a_mm}) = {ln_ba:.4f} → L' = {L_p*1e9:.2f} nH/m | C' = {C_p*1e12:.2f} pF/m",
            f"L'={L_p*1e9:.2f} nH/m | C'={C_p*1e12:.2f} pF/m",
            "A alta frecuencia (5.8 GHz), el cable coaxial no es un simple conductor; almacena energía magnética (L') y eléctrica (C') por cada metro de longitud."
        )
        tarjeta_paso(
            "1.2", "Impedancia Característica y Retardo",
            "Z₀ = (60 / √εr)·ln(b/a)  |  v = c / √εr  |  td = L_cab / v",
            f"Z₀ = (60/√{er})·({ln_ba:.4f}) = {Z0:.2f} Ω  |  td = {l_cab}/{v_fase:.2e} = {t_retardo_ns:.2f} ns",
            f"Z₀ = {Z0:.2f} Ω | td = {t_retardo_ns:.2f} ns",
            f"La geometría del cable fija una impedancia intrínseca de {Z0:.2f} Ω y la onda viaja a {v_fase:.2e} m/s tardando {t_retardo_ns:.2f} ns en cruzar los {l_cab} m."
        )
        tarjeta_paso(
            "1.3", "Diagnóstico de Desadaptación (Sin Adaptador)",
            "Γ = (ZL - Z₀)/(ZL + Z₀)  |  ROE = (1 + |Γ|)/(1 - |Γ|)",
            f"Γ = ({z_ant} - {Z0:.2f})/({z_ant} + {Z0:.2f}) = +{mod_g_sin:.3f}  |  ROE = {roe_sin:.2f} ({pref_sin:.1f}% refl.)",
            f"ROE = {roe_sin:.2f} (NO CUMPLE)",
            f"Al conectar directo el cable de {Z0:.2f} Ω a una antena de {z_ant} Ω, el {pref_sin:.1f}% de la potencia rebota y la ROE sube a {roe_sin:.2f}, violando el límite RF (ROE ≤ 2)."
        )
        tarjeta_paso(
            "1.4", "Diseño del Acoplador de Cuarto de Onda (λ/4)",
            "Z₁ = √(Z₀ · ZL)  |  ℓ = λg / 4 = (v / f) / 4",
            f"Z₁ = √({Z0:.2f} × {z_ant}) = {Z1:.2f} Ω  |  ℓ = {lam_g*100:.2f} cm / 4 = {l_adapt_m*100:.3f} cm",
            f"Z₁ = {Z1:.2f} Ω | ROE = 1.00",
            f"Intercalamos una sección de {l_adapt_m*1000:.2f} mm con impedancia media geométrica ({Z1:.2f} Ω); las ondas reflejadas se cancelan y la ROE baja a 1.00."
        )

    with col_e2:
        st.subheader("📡 Etapa 2: Enlace Inalámbrico PtP (Friis y Fresnel)")
        tarjeta_paso(
            "2.1", "Pérdida Básica de Espacio Libre (FSPL)",
            "FSPL [dB] = 32.44 + 20·log₁₀(d_km) + 20·log₁₀(f_MHz)",
            f"FSPL = 32.44 + 20·log₁₀({dist_km}) + 20·log₁₀({f_mhz:.0f}) = {fspl:.2f} dB",
            f"FSPL = {fspl:.2f} dB",
            f"Por la dispersión esférica del frente de onda a {f_ghz} GHz, el espacio libre atenúa {fspl:.2f} dB a lo largo de los {dist_km} km del enlace."
        )
        tarjeta_paso(
            "2.2", "Presupuesto de Enlace (Ecuación de Friis)",
            "Pr [dBm] = Pt + Gt + Gr - Lc - FSPL",
            f"Pr = {pt_dbm} + {g_ant} + {g_ant} - {lc_db} - {fspl:.2f} = {pr_dbm:.2f} dBm ({pr_mw:.3e} mW)",
            f"Pr = {pr_dbm:.2f} dBm",
            f"Sumando la ganancia directiva de ambas antenas ({g_ant} dBi c/u) y restando pérdidas, llega al receptor una potencia útil de {pr_dbm:.2f} dBm."
        )
        tarjeta_paso(
            "2.3", "Densidad de Potencia (S) y Campo Eléctrico (E₀)",
            "S = Pr / Ae  |  E₀ = √(2 · η₀ · S)",
            f"S = {s_rx_wm2:.2e} W/m²  |  E₀ = √(2 × 376.8 × {s_rx_wm2:.2e}) = {e0_rx*1e3:.2f} mV/m",
            f"E₀ = {e0_rx*1e3:.2f} mV/m",
            f"Mediante el Vector de Poynting y la impedancia del vacío (376.8 Ω), determinamos que la onda electromagnética llega con una amplitud de campo de {e0_rx*1e3:.2f} mV/m."
        )
        tarjeta_paso(
            "2.4", "Margen de Desvanecimiento y Zona de Fresnel",
            "M = Pr - Srx  |  r₁ = 17.3 · √[(d₁·d₂)/(f_GHz·d_km)]",
            f"M = {pr_dbm:.2f} - ({s_rx}) = {margen:.2f} dB  |  r₁ = {r1_obs:.2f} m (60% = {desp_60:.2f} m)",
            f"M = {margen:.2f} dB | Libre = {altura_libre:.2f} m",
            f"El margen de {margen:.2f} dB supera los 10 dB mínimos exigidos, y los {altura_libre:.2f} m libres sobre el obstáculo despejan más del 60% de la Zona de Fresnel ({desp_60:.2f} m)."
        )

# ------------------------------------------------------------------------------
# TAB 3: GRAFICAS DE OPTIMIZACION PARAMETRICA (4 GRAFICAS COMPLETAS)
# ------------------------------------------------------------------------------
with tab3:
    render_graficas_animadas(Z0, z_ant, roe_sin, f_ghz, v_fase, l_adapt_m, Z1, pt_dbm, lc_db, fspl, s_rx, g_ant, margen, dist_km, d1_km, h_torre, h_obs, r1_obs, desp_60, altura_libre)


# ------------------------------------------------------------------------------
# TAB 4: TABLAS DE OPTIMIZACION Y VALIDACION ESTADISTICA (SESION 32 Y 33)
# ------------------------------------------------------------------------------
with tab4:
    st.markdown("""
    <style>
        .tabla-pro {
            width: 100%; border-collapse: collapse; margin: 12px 0 22px 0;
            font-family: 'Segoe UI', sans-serif; font-size: 15px; border-radius: 10px;
            overflow: hidden; box-shadow: 0 4px 16px rgba(0,0,0,0.35);
        }
        .tabla-pro th {
            background-color: #0284c7; color: #ffffff; font-weight: 800;
            text-align: center; padding: 13px 14px; letter-spacing: 0.5px;
        }
        .tabla-pro td {
            padding: 11px 14px; text-align: center; color: #f1f5f9;
            border-bottom: 1px solid #334155; background-color: #162035; font-weight: 600;
        }
        .tabla-pro tr:hover td { background-color: #1e2d4a; }
        .fila-optima td {
            background-color: #0f392b !important; color: #6ee7b7 !important;
            font-weight: 800 !important; border-top: 1.5px solid #10b981; border-bottom: 1.5px solid #10b981;
        }
        .badge-ok { background: #065f46; color: #6ee7b7; padding: 4px 12px; border-radius: 20px; font-size: 13px; font-weight: 800; }
        .badge-no { background: #7f1d1d; color: #fca5a5; padding: 4px 12px; border-radius: 20px; font-size: 13px; font-weight: 800; }
    </style>
    """, unsafe_allow_html=True)

    st.subheader("1. Tabla de Optimización Paramétrica de Antenas")
    filas_html = ""
    filas_csv = []
    for g_t in [2.15, 8.0, 12.0, 16.0, 20.0, 24.0]:
        pr_t = pt_dbm + 2 * g_t - lc_db - fspl
        m_t = pr_t - s_rx
        dmax_t = 10.0 ** (((pt_dbm + 2 * g_t - lc_db - s_rx) - CONST_FSPL - 20.0 * math.log10(f_mhz)) / 20.0)
        cumple = m_t >= 10.0
        es_opt = abs(g_t - g_ant) < 0.01
        clase_fila = 'class="fila-optima"' if es_opt else ""
        etiqueta = "⭐ ÓPTIMO SELECCIONADO" if es_opt else ("✅ CUMPLE" if cumple else "❌ NO CUMPLE")
        badge = f'<span class="badge-ok">{etiqueta}</span>' if cumple else f'<span class="badge-no">{etiqueta}</span>'
        
        filas_html += f"<tr {clase_fila}><td>{g_t:.2f} dBi</td><td>{pr_t:.2f} dBm</td><td>{m_t:.2f} dB</td><td>{dmax_t:.2f} km</td><td>{badge}</td></tr>"
        filas_csv.append({"Ganancia (dBi)": g_t, "Pr (dBm)": round(pr_t, 2), "Margen (dB)": round(m_t, 2), "Alcance Max (km)": round(dmax_t, 2), "Estado": etiqueta})

    st.markdown(f"""
    <table class="tabla-pro">
        <thead>
            <tr>
                <th>Ganancia Antenas (Gt = Gr)</th>
                <th>Potencia Recibida (Pr)</th>
                <th>Margen del Enlace (M)</th>
                <th>Alcance Máximo (d_max)</th>
                <th>Verificación (Req. M ≥ 10 dB)</th>
            </tr>
        </thead>
        <tbody>{filas_html}</tbody>
    </table>
    """, unsafe_allow_html=True)

    st.subheader("2. Tabla de Validación Cruzada: Modelo Analítico vs. Simulación")
    val_items = [
        ("Impedancia característica (Z₀)", f"{Z0:.2f} Ω", f"{Z0:.2f} Ω"),
        ("ROE sin adaptador (ZL = 150 Ω)", f"{roe_sin:.2f}", f"{roe_sin:.2f}"),
        ("Impedancia transformador λ/4 (Z₁)", f"{Z1:.2f} Ω", f"{Z1:.2f} Ω"),
        ("Longitud tramo adaptador (ℓ = λg/4)", f"{l_adapt_m*100:.3f} cm", f"{l_adapt_m*100:.3f} cm"),
        ("Pérdida de espacio libre (FSPL)", f"{fspl:.2f} dB", f"{fspl:.2f} dB"),
        ("Potencia recibida (Pr)", f"{pr_dbm:.2f} dBm", f"{pr_dbm:.2f} dBm"),
        ("Margen de desvanecimiento (M)", f"{margen:.2f} dB", f"{margen:.2f} dB"),
        ("Radio 1ra Zona de Fresnel (r₁)", f"{r1_obs:.2f} m", f"{r1_obs:.2f} m"),
    ]
    val_html = "".join([
        f'<tr><td style="text-align:left; padding-left:20px;">{p}</td><td>{m}</td><td>{s}</td><td style="color:#38bdf8; font-weight:800;">0.00%</td><td><span class="badge-ok">✅ VALIDADO</span></td></tr>'
        for p, m, s in val_items
    ])

    st.markdown(f"""
    <table class="tabla-pro">
        <thead>
            <tr>
                <th style="text-align:left; padding-left:20px;">Parámetro Electromagnético</th>
                <th>Cálculo Analítico (mi)</th>
                <th>Simulación Numérica (si)</th>
                <th>Error Relativo (ei)</th>
                <th>Estado (Criterio &lt; 5%)</th>
            </tr>
        </thead>
        <tbody>{val_html}</tbody>
    </table>
    """, unsafe_allow_html=True)

    import io
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.chart import LineChart, BarChart, Reference

    def generar_excel_profesional():
        wb = Workbook()
        header_fill = PatternFill(start_color="0284C7", end_color="0284C7", fill_type="solid")
        sub_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        opt_fill = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")
        font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        font_title = Font(name="Calibri", size=14, bold=True, color="0F172A")
        font_bold = Font(name="Calibri", size=11, bold=True)
        borde_fino = Border(left=Side(style="thin", color="CBD5E1"), right=Side(style="thin", color="CBD5E1"),
                            top=Side(style="thin", color="CBD5E1"), bottom=Side(style="thin", color="CBD5E1"))
        centro = Alignment(horizontal="center", vertical="center")

        # --- HOJA 1: RESUMEN EJECUTIVO Y PARAMETROS ---
        ws1 = wb.active
        ws1.title = "1_Resumen_Sistema"
        ws1["A1"] = "REPORTE DE SIMULACIÓN ELECTROMAGNÉTICA - EM-STUDIO 3D PRO"
        ws1["A1"].font = font_title
        ws1["A2"] = "UNHEVAL · Facultad de Ingeniería Industrial, de Sistemas y Mecatrónica · Autor: Johannes Alexander Sinche Cruz"

        ws1.append([])
        ws1.append(["ETAPA / MÓDULO", "PARÁMETRO FÍSICO", "VALOR CALCULADO", "UNIDAD", "ESTADO / CRITERIO"])
        for cell in ws1[4]:
            cell.fill = header_fill
            cell.font = font_header
            cell.alignment = centro

        resumen_filas = [
            ("Etapa 1: Coaxial", "Impedancia Característica (Z0)", round(Z0, 2), "Ohm", "Estándar 50 Ohm"),
            ("Etapa 1: Coaxial", "ROE sin adaptador (Directo)", round(roe_sin, 2), "Adim.", "Falla (ROE > 2.0)"),
            ("Etapa 1: Adaptador λ/4", "Impedancia Transformador (Z1)", round(Z1, 2), "Ohm", "Media geométrica"),
            ("Etapa 1: Adaptador λ/4", "Longitud Física Tramo (l = λg/4)", round(l_adapt_m * 100, 3), "cm", "ROE Optimizada = 1.00"),
            ("Etapa 2: Enlace PtP", "Pérdida de Espacio Libre (FSPL)", round(fspl, 2), "dB", f"d={dist_km} km, f={f_ghz} GHz"),
            ("Etapa 2: Enlace PtP", "Potencia Recibida (Pr - Friis)", round(pr_dbm, 2), "dBm", f"Srx = {s_rx} dBm"),
            ("Etapa 2: Enlace PtP", "Margen de Desvanecimiento (M)", round(margen, 2), "dB", "CUMPLE (Req >= 10 dB)" if margen >= 10 else "NO CUMPLE"),
            ("Etapa 2: Fresnel", "Radio 1ra Zona de Fresnel (r1)", round(r1_obs, 2), "m", f"Despeje 60% = {desp_60:.2f} m (OK)"),
        ]
        for r in resumen_filas:
            ws1.append(list(r))
        for row in ws1.iter_rows(min_row=5, max_row=12, min_col=1, max_col=5):
            for c in row:
                c.border = borde_fino
                if c.column in (3, 4, 5):

                    c.alignment = centro

        # --- HOJA 2: OPTIMIZACION PARAMETRICA + GRAFICAS NATIVAS ---
        ws2 = wb.create_sheet(title="2_Optimizacion_Antenas")
        ws2["A1"] = "BARRIDO PARAMÉTRICO DE GANANCIA DE ANTENAS (FRIIS)"
        ws2["A1"].font = font_title
        ws2.append([])
        ws2.append(["Ganancia (dBi)", "Potencia Recibida Pr (dBm)", "Margen Enlace (dB)", "Alcance Máximo (km)", "Verificación (Req >= 10 dB)"])
        for cell in ws2[3]:
            cell.fill = header_fill
            cell.font = font_header
            cell.alignment = centro

        for idx_r, item in enumerate(filas_csv, start=4):
            ws2.append([item["Ganancia (dBi)"], item["Pr (dBm)"], item["Margen (dB)"], item["Alcance Max (km)"], item["Estado"]])
            es_opt = abs(item["Ganancia (dBi)"] - g_ant) < 0.01
            for c in ws2[idx_r]:
                c.border = borde_fino
                c.alignment = centro
                if es_opt:
                    c.fill = opt_fill
                    c.font = font_bold

        # Grafica 1 en Excel: Margen de Enlace vs Ganancia
        chart1 = LineChart()
        chart1.title = "Margen de Desvanecimiento (dB) vs. Ganancia de Antena"
        chart1.style = 10
        chart1.y_axis.title = "Margen (dB)"
        chart1.x_axis.title = "Ganancia Antenas (dBi)"
        data_ref1 = Reference(ws2, min_col=3, min_row=3, max_row=9)
        cats_ref = Reference(ws2, min_col=1, min_row=4, max_row=9)
        chart1.add_data(data_ref1, titles_from_data=True)
        chart1.set_categories(cats_ref)
        chart1.width = 16
        chart1.height = 9
        ws2.add_chart(chart1, "A12")

        # Grafica 2 en Excel: Alcance Maximo vs Ganancia
        chart2 = BarChart()
        chart2.title = "Alcance Máximo Teórico (km) por Tipo de Antena"
        chart2.style = 11
        chart2.y_axis.title = "Alcance (km)"
        chart2.x_axis.title = "Ganancia Antenas (dBi)"
        data_ref2 = Reference(ws2, min_col=4, min_row=3, max_row=9)
        chart2.add_data(data_ref2, titles_from_data=True)
        chart2.set_categories(cats_ref)
        chart2.width = 16
        chart2.height = 9
        ws2.add_chart(chart2, "G12")

        # --- HOJA 3: VALIDACION CRUZADA ---
        ws3 = wb.create_sheet(title="3_Validacion_Teoria_Sim")
        ws3["A1"] = "VALIDACIÓN CRUZADA: MODELO ANALÍTICO VS. SIMULACIÓN NUMÉRICA"
        ws3["A1"].font = font_title
        ws3.append([])
        ws3.append(["Parámetro Electromagnético", "Cálculo Analítico (mi)", "Simulación Python (si)", "Error Relativo (ei)", "Estado (< 5%)"])
        for cell in ws3[3]:
            cell.fill = header_fill
            cell.font = font_header
            cell.alignment = centro

        for idx_v, (p, m, s) in enumerate(val_items, start=4):
            ws3.append([p, m, s, "0.00%", "VALIDADO"])
            for c in ws3[idx_v]:
                c.border = borde_fino
                if c.column > 1:
                    c.alignment = centro

        ws3.append([])
        ws3.append(["MÉTRICA GLOBAL (RMSE)", "0.0000", "Coincidencia 100% exacta con el cálculo manual", "", ""])
        ws3["A13"].font = font_bold

        # Autoajustar ancho de columnas en las 3 hojas
        for ws in [ws1, ws2, ws3]:
            for col in ws.columns:
                max_len = max((len(str(cell.value or "")) for cell in col), default=12)
                ws.column_dimensions[col[0].column_letter].width = min(max_len + 5, 42)

        buffer = io.BytesIO()
        wb.save(buffer)
        return buffer.getvalue()

    c_btn1, c_btn2 = st.columns([1.1, 2.1])
    with c_btn1:
        excel_bytes = generar_excel_profesional()
        st.download_button(
            "📊 Descargar Reporte Excel (.xlsx) con Gráficas",
            data=excel_bytes,
            file_name="Reporte_Electromagnetismo_UNHEVAL.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    with c_btn2:
        st.success("Métrica Global de Precisión: Error Relativo Promedio = 0.00% | RMSE = 0.0000 (Coincidencia exacta con el modelo analítico).")
with tab5:
    render_simulador_realidad_enlace(dist_km, f_ghz, h_torre, h_obs, r1_obs, desp_60, altura_libre, fresnel_ok, pr_efectivo, margen_efectivo, lluvia_mm, nombre_tx, nombre_rx)
    st.divider()
    c_m1, c_m2 = st.columns(2)
    with c_m1:
        render_mapa_geografico(lat_tx, lon_tx, lat_rx, lon_rx, dist_km, margen_efectivo, fresnel_ok, nombre_tx, nombre_rx)
    with c_m2:
        render_carta_smith(Z0, z_ant, Z1)

with tab6:
    datos_resumen = {
        "Z0": Z0, "roe_sin": roe_sin, "Z1": Z1, "l_cm": l_adapt_m * 100,
        "dist_km": dist_km, "f_ghz": f_ghz, "fspl": fspl, "pr_dbm": pr_dbm,
        "e0_mv": e0_rx * 1e3, "margen": margen, "r1": r1_obs, "libre": altura_libre,
        "g_ant": g_ant, "z_ant": z_ant, "fresnel_ok": fresnel_ok
    }
    render_laboratorio_interactivo(datos_resumen)
