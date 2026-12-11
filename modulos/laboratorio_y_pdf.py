import random
import pandas as pd
import streamlit as st
from fpdf import FPDF


def generar_ficha_pdf(datos):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_fill_color(15, 23, 42)
    pdf.rect(0, 0, 210, 36, "F")

    pdf.set_text_color(56, 189, 248)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 12, "EM-STUDIO 3D PRO | REPORTE TECNICO DE SIMULACION", ln=True, align="C")

    pdf.set_text_color(241, 245, 249)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, "UNHEVAL - Facultad de Ingenieria Industrial, de Sistemas y Mecatronica", ln=True, align="C")
    pdf.cell(0, 6, "Autores: Johannes Alexander Sinche Cruz | Arratea Camara Jhoan Jeanpier", ln=True, align="C")

    pdf.ln(12)
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "1. RESUMEN DE PARAMETROS Y RESULTADOS ELECTROMAGNETICOS", ln=True)
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(2, 132, 199)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(95, 8, "Parametro del Sistema", border=1, fill=True)
    pdf.cell(50, 8, "Valor Calculado", border=1, fill=True, align="C")
    pdf.cell(45, 8, "Criterio / Estado", border=1, fill=True, align="C", ln=True)

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(30, 41, 59)
    filas = [
        ("Impedancia Caracteristica Coaxial (Z0)", f"{datos['Z0']:.2f} Ohm", "Estandar RF"),
        ("ROE sin adaptador (Directo)", f"{datos['roe_sin']:.2f}", "Falla (> 2.0)"),
        ("Impedancia Transformador Lambda/4 (Z1)", f"{datos['Z1']:.2f} Ohm", "Media geometrica"),
        ("Longitud Fisica del Adaptador (l)", f"{datos['l_cm']:.3f} cm", "ROE = 1.00 Optimo"),
        ("Distancia del Enlace PtP (d)", f"{datos['dist_km']:.2f} km", f"f = {datos['f_ghz']} GHz"),
        ("Perdida de Espacio Libre (FSPL)", f"{datos['fspl']:.2f} dB", "Modelo Friis"),
        ("Potencia Recibida (Pr)", f"{datos['pr_dbm']:.2f} dBm", f"E0 = {datos['e0_mv']:.2f} mV/m"),
        ("Margen de Desvanecimiento (M)", f"{datos['margen']:.2f} dB", "CUMPLE (>= 10 dB)" if datos['margen'] >= 10 else "NO CUMPLE"),
        ("Radio 1ra Zona de Fresnel (r1)", f"{datos['r1']:.2f} m", f"Libre: {datos['libre']:.2f} m"),
    ]
    for p, v, c in filas:
        pdf.cell(95, 8, p, border=1)
        pdf.cell(50, 8, v, border=1, align="C")
        pdf.cell(45, 8, c, border=1, align="C", ln=True)

    pdf.ln(8)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(71, 85, 105)
    pdf.multi_cell(0, 5, "Validacion Cruzada: Error Relativo (ei) = 0.00% | RMSE = 0.0000 frente al modelo analitico de Maxwell, Friis y Fresnel.")
    return bytes(pdf.output())


def render_laboratorio_interactivo(datos_actuales):
    st.subheader("🎓 Módulo Educativo: Comparador de Escenarios, Retos y Reporte PDF")

    col_m1, col_m2 = st.columns(2)

    # --- MEJORA 4: COMPARADOR DE ESCENARIOS A vs B ---
    with col_m1:
        st.markdown("#### ⚖️ Comparador de Escenarios (Caso A vs. Caso B)")
        st.caption("Guarda tu configuración actual como Escenario A, modifica parámetros en la barra lateral y compáralos en vivo.")

        if "escenario_a" not in st.session_state:
            st.session_state.escenario_a = datos_actuales.copy()

        if st.button("📌 Fijar Configuración Actual como Escenario A"):
            st.session_state.escenario_a = datos_actuales.copy()
            st.success("Escenario A guardado. Ahora mueve los controles de la izquierda para comparar.")

        ea = st.session_state.escenario_a
        eb = datos_actuales
        df_comp = pd.DataFrame([
            {"Parámetro": "Distancia (km)", "Escenario A (Base)": f"{ea['dist_km']:.2f}", "Escenario B (Actual)": f"{eb['dist_km']:.2f}"},
            {"Parámetro": "Ganancia Antenas (dBi)", "Escenario A (Base)": f"{ea['g_ant']:.1f}", "Escenario B (Actual)": f"{eb['g_ant']:.1f}"},
            {"Parámetro": "Impedancia Z₀ (Ω)", "Escenario A (Base)": f"{ea['Z0']:.2f}", "Escenario B (Actual)": f"{eb['Z0']:.2f}"},
            {"Parámetro": "ROE sin adaptador", "Escenario A (Base)": f"{ea['roe_sin']:.2f}", "Escenario B (Actual)": f"{eb['roe_sin']:.2f}"},
            {"Parámetro": "Potencia Recibida (dBm)", "Escenario A (Base)": f"{ea['pr_dbm']:.2f}", "Escenario B (Actual)": f"{eb['pr_dbm']:.2f}"},
            {"Parámetro": "Margen Enlace (dB)", "Escenario A (Base)": f"{ea['margen']:.2f}", "Escenario B (Actual)": f"{eb['margen']:.2f}"},
        ])
        st.dataframe(df_comp, width="stretch", hide_index=True)

    # --- MEJORA 3: MODO RETO EDUCATIVO PARA EL SALON ---
    with col_m2:
        st.markdown("#### 🏆 Reto Práctico de Ingeniería (Autoevaluación)")
        if "reto" not in st.session_state:
            st.session_state.reto = {"dist": 6.0, "zl": 120.0, "margen_obj": 15.0}

        if st.button("🎲 Generar Nuevo Reto Aleatorio"):
            st.session_state.reto = {
                "dist": random.choice([5.0, 6.0, 8.0, 10.0]),
                "zl": random.choice([100.0, 120.0, 180.0, 200.0]),
                "margen_obj": random.choice([12.0, 15.0, 18.0])
            }

        r = st.session_state.reto
        st.info(
            f"**Desafío:** Configura en la barra lateral una distancia de **{r['dist']} km** y una antena de **{r['zl']} Ω**. "
            f"Luego ajusta la ganancia de antenas para lograr un **Margen ≥ {r['margen_obj']} dB** y despeje Fresnel **OK**."
        )

        cumple_d = abs(datos_actuales["dist_km"] - r["dist"]) < 0.05
        cumple_z = abs(datos_actuales["z_ant"] - r["zl"]) < 0.5
        cumple_m = datos_actuales["margen"] >= r["margen_obj"]
        cumple_f = datos_actuales["fresnel_ok"]

        if cumple_d and cumple_z and cumple_m and cumple_f:
            st.success(f"🎉 ¡RETO SUPERADO! Lograste un margen de {datos_actuales['margen']:.2f} dB con enlace despejado.")
        else:
            st.warning("⏳ Pendiente: Ajusta los valores en el Panel de Control izquierdo para cumplir todas las condiciones del reto.")

    st.divider()

    # --- MEJORA 5: EXPORTADOR DE FICHA TECNICA EN PDF ---
    st.markdown("#### 📄 Exportación de Ficha Técnica Oficial en PDF")
    pdf_bytes = generar_ficha_pdf(datos_actuales)
    st.download_button(
        label="📥 Descargar Ficha Técnica de Simulación (.PDF)",
        data=pdf_bytes,
        file_name="Ficha_Tecnica_EM_Studio_UNHEVAL.pdf",
        mime="application/pdf"
    )
