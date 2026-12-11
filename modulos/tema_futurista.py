import streamlit as st

def aplicar_hud_futurista(lluvia_mm=0.0, hum_pct=65.0, temp_c=22.0):
    # Determinar el estado atmosferico en tiempo real para el fondo de la barra lateral
    if lluvia_mm > 0.05:
        estado_clima = "🌧️ TORMENTA / LLUVIA ACTIVA"
        color_clima = "#38bdf8"
        bg_sidebar = """
            background-color: #040b1a !important;
            background-image:
                repeating-linear-gradient(108deg, transparent 0px, transparent 18px, rgba(56, 189, 248, 0.22) 19px, transparent 21px),
                repeating-linear-gradient(108deg, transparent 0px, transparent 34px, rgba(125, 211, 252, 0.14) 35px, transparent 37px),
                linear-gradient(180deg, rgba(6, 15, 34, 0.94) 0%, rgba(12, 28, 58, 0.96) 100%) !important;
            background-size: 120px 120px, 180px 180px, 100% 100% !important;
            animation: climaAnim 1.1s linear infinite !important;
        """
        keyframes_clima = """
            @keyframes climaAnim {
                0% { background-position: 0px 0px, 0px 0px, center; }
                100% { background-position: -38px 120px, -55px 180px, center; }
            }
        """
    elif hum_pct >= 80.0:
        estado_clima = "🌫️ NEBLINA / ALTA HUMEDAD"
        color_clima = "#94a3b8"
        bg_sidebar = """
            background-color: #070e1d !important;
            background-image:
                radial-gradient(circle at 30% 25%, rgba(148, 163, 184, 0.22) 0%, transparent 55%),
                radial-gradient(circle at 75% 70%, rgba(56, 189, 248, 0.16) 0%, transparent 60%),
                linear-gradient(180deg, rgba(8, 16, 32, 0.96) 0%, rgba(15, 28, 52, 0.96) 100%) !important;
            background-size: 200% 200%, 200% 200%, 100% 100% !important;
            animation: climaAnim 9s ease-in-out infinite alternate !important;
        """
        keyframes_clima = """
            @keyframes climaAnim {
                0% { background-position: 0% 0%, 100% 100%, center; }
                100% { background-position: 100% 50%, 0% 50%, center; }
            }
        """
    else:
        estado_clima = "☀️ CIELO DESPEJADO / ÓPTIMO"
        color_clima = "#fbbf24"
        bg_sidebar = """
            background-color: #060d1f !important;
            background-image:
                radial-gradient(circle at 85% 8%, rgba(251, 191, 36, 0.26) 0%, rgba(245, 158, 11, 0.08) 32%, transparent 65%),
                linear-gradient(180deg, rgba(7, 15, 36, 0.95) 0%, rgba(12, 25, 54, 0.96) 100%) !important;
            background-size: 140% 140%, 100% 100% !important;
            animation: climaAnim 6s ease-in-out infinite alternate !important;
        """
        keyframes_clima = """
            @keyframes climaAnim {
                0% { background-position: 0% 0%, center; }
                100% { background-position: 20% 15%, center; }
            }
        """

    # Inyectar insignia de estado climatico dentro de la barra lateral
    st.sidebar.markdown(f"""
    <div style="background: rgba(8, 16, 36, 0.82); border: 1px solid {color_clima};
                border-radius: 8px; padding: 7px 10px; margin-bottom: 10px; text-align: center;
                box-shadow: 0 0 14px rgba(56, 189, 248, 0.25);">
        <div style="font-size: 10.5px; color: #94a3b8; letter-spacing: 1px;">ENTORNO ATMOSFÉRICO EN VIVO</div>
        <div style="font-size: 12.5px; font-weight: 800; color: {color_clima}; margin-top: 2px;">{estado_clima}</div>
        <div style="font-size: 11px; color: #e2e8f0; margin-top: 2px;">🌡️ {temp_c}°C · 💧 {hum_pct}% · 🌧️ {lluvia_mm} mm/h</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <style>
        @import url('https://googleapis.com');

        {keyframes_clima}

        /* 1. FONDO ESPACIAL CON GRILLA HOLOGRAFICA EN MOVIMIENTO */
        @keyframes gridMove {{
            0% {{ background-position: 0px 0px, 0px 0px, center center; }}
            100% {{ background-position: 60px 60px, 60px 60px, center center; }}
        }}
        .stApp {{
            background-color: #02050e !important;
            background-image:
                linear-gradient(rgba(56, 189, 248, 0.07) 1px, transparent 1px),
                linear-gradient(90deg, rgba(56, 189, 248, 0.07) 1px, transparent 1px),
                radial-gradient(circle at 50% 10%, rgba(14, 165, 233, 0.22) 0%, rgba(2, 5, 14, 0.98) 75%) !important;
            background-size: 60px 60px, 60px 60px, 100% 100% !important;
            animation: gridMove 16s linear infinite !important;
            font-family: 'Rajdhani', sans-serif !important;
        }}

        /* 2. BARRA LATERAL VINCULADA AL CLIMA EN TIEMPO REAL */
        section[data-testid="stSidebar"] {{
            {bg_sidebar}
            border-right: 2px solid {color_clima} !important;
            box-shadow: 6px 0 35px rgba(2, 132, 199, 0.28) !important;
        }}
        section[data-testid="stSidebar"] input {{
            background-color: rgba(8, 16, 36, 0.88) !important;
            border: 1px solid #38bdf8 !important;
            color: #38bdf8 !important;
            font-family: 'JetBrains Mono', monospace !important;
            box-shadow: inset 0 0 10px rgba(56, 189, 248, 0.25) !important;
        }}

        /* 3. TITULOS CON TIPOGRAFIA SCI-FI Y RESPLANDOR NEON */
        h1 {{
            font-family: 'Orbitron', sans-serif !important;
            font-weight: 900 !important;
            background: linear-gradient(90deg, #ffffff, #38bdf8, #34d399) !important;
            -webkit-background-clip: text !important;
            -webkit-text-fill-color: transparent !important;
            filter: drop-shadow(0 0 14px rgba(56, 189, 248, 0.5)) !important;
        }}
        h2, h3, h4 {{
            font-family: 'Orbitron', sans-serif !important;
            letter-spacing: 1px !important;
            color: #e0f2fe !important;
            text-shadow: 0 0 12px rgba(56, 189, 248, 0.45) !important;
        }}

        /* 4. TARJETAS KPI BISELADAS TIPO HUD CON PULSO NEON */
        @keyframes holoBorder {{
            0%, 100% {{ box-shadow: 0 0 18px rgba(14, 165, 233, 0.3), inset 0 0 14px rgba(56, 189, 248, 0.12); }}
            50% {{ box-shadow: 0 0 28px rgba(16, 185, 129, 0.45), inset 0 0 18px rgba(52, 211, 153, 0.18); }}
        }}
        div[data-testid="stMetric"] {{
            background: linear-gradient(145deg, rgba(8, 16, 36, 0.85), rgba(15, 28, 58, 0.85)) !important;
            backdrop-filter: blur(14px) !important;
            border: 1.5px solid #38bdf8 !important;
            clip-path: polygon(12px 0, 100% 0, 100% calc(100% - 12px), calc(100% - 12px) 100%, 0 100%, 0 12px) !important;
            padding: 15px 15px !important;
            animation: holoBorder 3.5s ease-in-out infinite !important;
            transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
        }}
        div[data-testid="stMetric"]:hover {{
            transform: translateY(-6px) scale(1.03) !important;
            border-color: #34d399 !important;
        }}
        div[data-testid="stMetricValue"] div {{
            font-family: 'Orbitron', monospace !important;
            font-size: 20px !important;
            letter-spacing: 0.5px !important;
            text-shadow: 0 0 14px rgba(56, 189, 248, 0.6) !important;
        }}

        /* 5. CAJAS DE INTERPRETACION Y TABLAS CYBER-GRID */
        .explica-box {{
            background: linear-gradient(90deg, rgba(8, 16, 36, 0.88), rgba(14, 28, 56, 0.85)) !important;
            border: 1px solid rgba(56, 189, 248, 0.45) !important;
            border-left: 5px solid #34d399 !important;
            clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 14px, 100% 100%, 0 100%) !important;
            font-family: 'Rajdhani', sans-serif !important;
            font-size: 15.5px !important;
            box-shadow: 0 6px 24px rgba(0, 0, 0, 0.5) !important;
        }}
        .tabla-pro {{
            border: 1.5px solid #38bdf8 !important;
            box-shadow: 0 0 25px rgba(2, 132, 199, 0.3) !important;
            font-family: 'JetBrains Mono', monospace !important;
            font-size: 13.5px !important;
        }}
        .tabla-pro th {{
            background: linear-gradient(90deg, #0369a1, #0284c7, #0d9488) !important;
            font-family: 'Orbitron', sans-serif !important;
            font-size: 12px !important;
            text-transform: uppercase !important;
        }}
        .tabla-pro td {{
            background-color: rgba(9, 17, 36, 0.9) !important;
            border-bottom: 1px solid rgba(56, 189, 248, 0.2) !important;
        }}
    </style>
    """, unsafe_allow_html=True)
def control_estres_climatico(temp_api, hum_api, lluvia_api, dist_km, f_ghz):
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🌦️ Simulador de Canal Atmosférico")
    modo_clima = st.sidebar.selectbox(
        "Escenario Meteorológico:",
        [
            "🛰️ Automático (API Satelital Huánuco)",
            "⛈️ Tormenta Severa (50 mm/h · Humedad 98%)",
            "🌫️ Neblina Densa Andina (2 mm/h · Humedad 92%)",
            "☀️ Cielo Despejado Óptimo (0 mm/h · Humedad 45%)"
        ]
    )

    if "Tormenta" in modo_clima:
        temp_c, hum_pct, lluvia_mm = 15.2, 98.0, 50.0
    elif "Neblina" in modo_clima:
        temp_c, hum_pct, lluvia_mm = 14.0, 92.0, 2.0
    elif "Despejado" in modo_clima:
        temp_c, hum_pct, lluvia_mm = 24.5, 45.0, 0.0
    else:
        temp_c, hum_pct, lluvia_mm = temp_api, hum_api, lluvia_api

    # Modelo simplificado ITU-R P.838 para atenuacion especifica por lluvia segun frecuencia
    k_lluvia = 0.004 * (f_ghz ** 1.65)
    aten_lluvia = round(k_lluvia * (lluvia_mm ** 0.95) * dist_km, 2)
    return temp_c, hum_pct, lluvia_mm, aten_lluvia
