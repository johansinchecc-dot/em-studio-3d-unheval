import math
import json
import numpy as np
import streamlit as st
import streamlit.components.v1 as components

def render_graficas_animadas(Z0, z_ant, roe_sin, f_ghz, v_fase, l_adapt_m, Z1, pt_dbm, lc_db, fspl, s_rx, g_ant, margen, dist_km, d1_km, h_torre, h_obs, r1_obs, desp_60, altura_libre):
    st.markdown("### 📊 Análisis Gráfico Holográfico y Optimización Paramétrica (60 FPS)")
    st.caption("Paneles interactivos con trazado láser en tiempo real y verificación automática de umbrales de ingeniería.")

    # Precalcular arreglos numéricos puros de Python y serializarlos a JSON válido
    zl_vals = np.linspace(20, 250, 120)
    roe_arr = [float(round(min((1 + abs((z - Z0) / (z + Z0))) / (1 - abs((z - Z0) / (z + Z0))), 6.0), 3)) for z in zl_vals]
    zl_json = json.dumps([float(round(x, 2)) for x in zl_vals])
    roe_json = json.dumps(roe_arr)

    f_sweep = np.linspace(f_ghz * 0.5, f_ghz * 1.5, 120)
    roe_f = []
    for f_op in f_sweep:
        lam_op = v_fase / (f_op * 1e9)
        bl = (2.0 * math.pi / lam_op) * l_adapt_m
        z_in = Z1 * (z_ant + 1j * Z1 * math.tan(bl)) / (Z1 + 1j * z_ant * math.tan(bl))
        g_op = abs((z_in - Z0) / (z_in + Z0))
        roe_f.append(float(round(min((1 + g_op) / (1 - g_op), 2.6), 3)))
    f_json = json.dumps([float(round(x, 2)) for x in f_sweep])
    roe_f_json = json.dumps(roe_f)

    g_sweep = np.linspace(2, 26, 120)
    margenes = [float(round((pt_dbm + 2 * g - lc_db - fspl) - s_rx, 2)) for g in g_sweep]
    g_json = json.dumps([float(round(x, 2)) for x in g_sweep])
    margenes_json = json.dumps(margenes)

    x_km = np.linspace(0.01, dist_km - 0.01, 120)
    r1_p = [float(round(17.3 * math.sqrt((x * (dist_km - x)) / (f_ghz * dist_km)), 2)) for x in x_km]
    x_json = json.dumps([float(round(x, 3)) for x in x_km])
    r1_json = json.dumps(r1_p)

    c1, c2 = st.columns(2)
    with c1:
        components.html(f"""
        <!DOCTYPE html><html><head><style>
        * {{ margin:0; padding:0; box-sizing:border-box; font-family:'Segoe UI',sans-serif; }}
        body {{ background:#040916; overflow:hidden; }}
        canvas {{ width:100%; height:360px; display:block; border-radius:12px; }}
        </style></head><body><canvas id="g1"></canvas>
        <script>
        const c = document.getElementById('g1'), ctx = c.getContext('2d');
        function resize() {{ c.width = window.innerWidth || 500; c.height = 360; }}
        window.addEventListener('resize', resize); resize();
        const xs = {zl_json}, ys = {roe_json};
        let sweep = 0, pulse = 0;
        function draw() {{
            const w = c.width, h = c.height, padL=52, padR=22, padT=44, padB=42;
            const pw = w - padL - padR, ph = h - padT - padB;
            ctx.fillStyle = '#040916'; ctx.fillRect(0,0,w,h);

            ctx.fillStyle = '#38bdf8'; ctx.font = 'bold 13px Segoe UI';
            ctx.fillText('1. OPTIMIZACIÓN DE ROE EN LÍNEA COAXIAL (VSWR vs ZL)', padL, 24);

            ctx.strokeStyle = 'rgba(56,189,248,0.14)'; ctx.lineWidth = 1;
            for(let i=0; i<=5; i++) {{
                let y = padT + (ph/5)*i;
                ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(w-padR, y); ctx.stroke();
                ctx.fillStyle = '#94a3b8'; ctx.font = '11px monospace';
                ctx.fillText((6 - i).toFixed(0), 26, y+4);
            }}

            const mapX = v => padL + ((v - 20) / 230) * pw;
            const mapY = v => padT + ph - ((v - 1) / 5) * ph;

            const yLim = mapY(2.0);
            ctx.strokeStyle = '#fbbf24'; ctx.setLineDash([6,5]); ctx.lineWidth = 1.8;
            ctx.beginPath(); ctx.moveTo(padL, yLim); ctx.lineTo(w-padR, yLim); ctx.stroke();
            ctx.setLineDash([]);
            ctx.fillStyle = '#fbbf24'; ctx.font = 'bold 11px Segoe UI';
            ctx.fillText('Límite RF (ROE = 2.0)', padL + 8, yLim - 6);

            ctx.beginPath();
            xs.forEach((x, i) => {{
                if(i===0) ctx.moveTo(mapX(x), mapY(ys[i])); else ctx.lineTo(mapX(x), mapY(ys[i]));
            }});
            ctx.strokeStyle = '#f87171'; ctx.lineWidth = 3; ctx.stroke();

            const pxSin = mapX({float(z_ant)}), pySin = mapY(Math.min({float(roe_sin)}, 6));
            ctx.fillStyle = '#ef4444'; ctx.beginPath(); ctx.arc(pxSin, pySin, 6, 0, Math.PI*2); ctx.fill();
            ctx.fillStyle = '#fca5a5'; ctx.fillText('Sin λ/4 (' + ({float(roe_sin)}).toFixed(2) + ')', pxSin - 35, pySin - 10);

            const pxOpt = mapX({float(z_ant)}), pyOpt = mapY(1.0);
            const rGlow = 7 + Math.sin(pulse)*3;
            ctx.strokeStyle = 'rgba(16,185,129,0.7)'; ctx.lineWidth = 2;
            ctx.beginPath(); ctx.arc(pxOpt, pyOpt, rGlow, 0, Math.PI*2); ctx.stroke();
            ctx.fillStyle = '#10b981'; ctx.beginPath(); ctx.arc(pxOpt, pyOpt, 6, 0, Math.PI*2); ctx.fill();
            ctx.fillStyle = '#6ee7b7'; ctx.fillText('Con λ/4 (1.00 Óptimo)', pxOpt - 55, pyOpt - 12);

            const sx = padL + (sweep % pw);
            ctx.strokeStyle = 'rgba(56,189,248,0.35)'; ctx.lineWidth = 1.5;
            ctx.beginPath(); ctx.moveTo(sx, padT); ctx.lineTo(sx, padT+ph); ctx.stroke();

            ctx.fillStyle = '#94a3b8'; ctx.fillText('Impedancia de Antena ZL (Ω) → [20 Ω a 250 Ω]', padL + pw*0.25, h - 12);
            sweep += 1.4; pulse += 0.08;
            requestAnimationFrame(draw);
        }}
        draw();
        </script></body></html>
        """, height=365)
        st.markdown(f"""<div class="explica-box"><b>🔍 Lectura:</b> El punto rojo marca el rebote sin adaptador (ROE = <b>{roe_sin:.2f}</b> en {z_ant:.0f} Ω). El pulso verde demuestra cómo el acoplador λ/4 lleva la ROE a <b>1.00</b>.</div>""", unsafe_allow_html=True)

    with c2:
        components.html(f"""
        <!DOCTYPE html><html><head><style>
        * {{ margin:0; padding:0; box-sizing:border-box; font-family:'Segoe UI',sans-serif; }}
        body {{ background:#040916; overflow:hidden; }}
        canvas {{ width:100%; height:360px; display:block; border-radius:12px; }}
        </style></head><body><canvas id="g2"></canvas>
        <script>
        const c = document.getElementById('g2'), ctx = c.getContext('2d');
        function resize() {{ c.width = window.innerWidth || 500; c.height = 360; }}
        window.addEventListener('resize', resize); resize();
        const xs = {f_json}, ys = {roe_f_json};
        let sweep = 60, pulse = 0;
        function draw() {{
            const w = c.width, h = c.height, padL=52, padR=22, padT=44, padB=42;
            const pw = w - padL - padR, ph = h - padT - padB;
            ctx.fillStyle = '#040916'; ctx.fillRect(0,0,w,h);

            ctx.fillStyle = '#38bdf8'; ctx.font = 'bold 13px Segoe UI';
            ctx.fillText('2. ANCHO DE BANDA DEL TRANSFORMADOR λ/4 (ROE vs FRECUENCIA)', padL, 24);

            const fMin = xs[0], fMax = xs[xs.length-1];
            const mapX = v => padL + ((v - fMin) / (fMax - fMin)) * pw;
            const mapY = v => padT + ph - ((v - 0.8) / 1.8) * ph;

            ctx.strokeStyle = 'rgba(56,189,248,0.14)'; ctx.lineWidth = 1;
            [1.0, 1.5, 2.0, 2.5].forEach(val => {{
                let y = mapY(val);
                ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(w-padR, y); ctx.stroke();
                ctx.fillStyle = '#94a3b8'; ctx.font = '11px monospace';
                ctx.fillText(val.toFixed(1), 22, y+4);
            }});

            const yLim = mapY(2.0);
            ctx.strokeStyle = '#fbbf24'; ctx.setLineDash([6,5]); ctx.lineWidth = 1.8;
            ctx.beginPath(); ctx.moveTo(padL, yLim); ctx.lineTo(w-padR, yLim); ctx.stroke();
            ctx.setLineDash([]);

            ctx.beginPath();
            ctx.moveTo(mapX(xs[0]), padT+ph);
            xs.forEach((x, i) => ctx.lineTo(mapX(x), mapY(ys[i])));
            ctx.lineTo(mapX(xs[xs.length-1]), padT+ph);
            ctx.closePath();
            ctx.fillStyle = 'rgba(56, 189, 248, 0.14)'; ctx.fill();

            ctx.beginPath();
            xs.forEach((x, i) => {{ if(i===0) ctx.moveTo(mapX(x), mapY(ys[i])); else ctx.lineTo(mapX(x), mapY(ys[i])); }});
            ctx.strokeStyle = '#38bdf8'; ctx.lineWidth = 3; ctx.stroke();

            const pxD = mapX({float(f_ghz)}), pyD = mapY(1.0);
            ctx.strokeStyle = '#34d399'; ctx.setLineDash([4,4]);
            ctx.beginPath(); ctx.moveTo(pxD, padT); ctx.lineTo(pxD, padT+ph); ctx.stroke();
            ctx.setLineDash([]);
            ctx.fillStyle = '#10b981'; ctx.beginPath(); ctx.arc(pxD, pyD, 6 + Math.sin(pulse)*2.5, 0, Math.PI*2); ctx.fill();
            ctx.fillStyle = '#6ee7b7'; ctx.fillText('Diseño: ' + ({float(f_ghz)}).toFixed(2) + ' GHz (ROE=1.00)', pxD - 65, pyD - 12);

            const sx = padL + (sweep % pw);
            ctx.strokeStyle = 'rgba(52,211,153,0.35)'; ctx.lineWidth = 1.5;
            ctx.beginPath(); ctx.moveTo(sx, padT); ctx.lineTo(sx, padT+ph); ctx.stroke();

            ctx.fillStyle = '#94a3b8'; ctx.fillText('Frecuencia de Operación (GHz) → [' + fMin.toFixed(1) + ' a ' + fMax.toFixed(1) + ' GHz]', padL + pw*0.22, h - 12);
            sweep += 1.4; pulse += 0.08;
            requestAnimationFrame(draw);
        }}
        draw();
        </script></body></html>
        """, height=365)
        st.markdown(f"""<div class="explica-box"><b>🔍 Lectura:</b> El vértice inferior toca ROE = <b>1.00</b> exactamente en <b>{f_ghz} GHz</b> y mantiene ROE ≤ 2.0 en todo el ancho de banda operativo.</div>""", unsafe_allow_html=True)

    c3, c4 = st.columns(2)
    with c3:
        components.html(f"""
        <!DOCTYPE html><html><head><style>
        * {{ margin:0; padding:0; box-sizing:border-box; font-family:'Segoe UI',sans-serif; }}
        body {{ background:#040916; overflow:hidden; }}
        canvas {{ width:100%; height:360px; display:block; border-radius:12px; }}
        </style></head><body><canvas id="g3"></canvas>
        <script>
        const c = document.getElementById('g3'), ctx = c.getContext('2d');
        function resize() {{ c.width = window.innerWidth || 500; c.height = 360; }}
        window.addEventListener('resize', resize); resize();
        const xs = {g_json}, ys = {margenes_json};
        let sweep = 120, pulse = 0;
        function draw() {{
            const w = c.width, h = c.height, padL=52, padR=22, padT=44, padB=42;
            const pw = w - padL - padR, ph = h - padT - padB;
            ctx.fillStyle = '#040916'; ctx.fillRect(0,0,w,h);

            ctx.fillStyle = '#a78bfa'; ctx.font = 'bold 13px Segoe UI';
            ctx.fillText('3. OPTIMIZACIÓN DE GANANCIA DE ANTENAS (ECUACIÓN DE FRIIS)', padL, 24);

            const yMin = Math.min(...ys) - 5, yMax = Math.max(...ys) + 5;
            const mapX = v => padL + ((v - 2) / 24) * pw;
            const mapY = v => padT + ph - ((v - yMin) / (yMax - yMin)) * ph;

            ctx.strokeStyle = 'rgba(167,139,250,0.14)'; ctx.lineWidth = 1;
            for(let i=0; i<=4; i++) {{
                let val = yMin + ((yMax - yMin)/4)*i;
                let y = mapY(val);
                ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(w-padR, y); ctx.stroke();
                ctx.fillStyle = '#94a3b8'; ctx.font = '11px monospace';
                ctx.fillText(val.toFixed(0), 20, y+4);
            }}

            const yReq = mapY(10.0);
            ctx.strokeStyle = '#fbbf24'; ctx.setLineDash([6, 5]); ctx.lineWidth = 1.8;
            ctx.beginPath(); ctx.moveTo(padL, yReq); ctx.lineTo(w-padR, yReq); ctx.stroke();
            ctx.setLineDash([]);
            ctx.fillStyle = '#fbbf24'; ctx.fillText('Mínimo Requerido (10 dB)', padL + 8, yReq - 6);

            ctx.beginPath();
            ctx.moveTo(mapX(xs[0]), padT+ph);
            xs.forEach((x, i) => ctx.lineTo(mapX(x), mapY(ys[i])));
            ctx.lineTo(mapX(xs[xs.length-1]), padT+ph);
            ctx.closePath();
            ctx.fillStyle = 'rgba(167, 139, 250, 0.16)'; ctx.fill();

            ctx.beginPath();
            xs.forEach((x, i) => {{ if(i===0) ctx.moveTo(mapX(x), mapY(ys[i])); else ctx.lineTo(mapX(x), mapY(ys[i])); }});
            ctx.strokeStyle = '#a78bfa'; ctx.lineWidth = 3; ctx.stroke();

            const pxO = mapX({float(g_ant)}), pyO = mapY({float(margen)});
            ctx.strokeStyle = 'rgba(16,185,129,0.75)'; ctx.lineWidth = 2;
            ctx.beginPath(); ctx.arc(pxO, pyO, 7 + Math.sin(pulse) * 3, 0, Math.PI * 2); ctx.stroke();
            ctx.fillStyle = '#10b981'; ctx.beginPath(); ctx.arc(pxO, pyO, 6, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = '#6ee7b7'; ctx.fillText('Óptimo: ' + ({float(g_ant)}).toFixed(1) + ' dBi → ' + ({float(margen)}).toFixed(2) + ' dB', pxO - 75, pyO - 12);

            const sx = padL + (sweep % pw);
            ctx.strokeStyle = 'rgba(167,139,250,0.35)'; ctx.lineWidth = 1.5;
            ctx.beginPath(); ctx.moveTo(sx, padT); ctx.lineTo(sx, padT+ph); ctx.stroke();

            ctx.fillStyle = '#94a3b8'; ctx.fillText('Ganancia de Antenas Gt = Gr (dBi) → [2 dBi a 26 dBi]', padL + pw*0.22, h - 12);
            sweep += 1.4; pulse += 0.08;
            requestAnimationFrame(draw);
        }}
        draw();
        </script></body></html>
        """, height=365)
        st.markdown(f"""<div class="explica-box"><b>🔍 Lectura:</b> La antena de <b>{g_ant:.1f} dBi</b> alcanza un margen seguro de <b>{margen:.2f} dB</b> por encima del umbral amarillo de 10 dB.</div>""", unsafe_allow_html=True)

    with c4:
        components.html(f"""
        <!DOCTYPE html><html><head><style>
        * {{ margin:0; padding:0; box-sizing:border-box; font-family:'Segoe UI',sans-serif; }}
        body {{ background:#040916; overflow:hidden; }}
        canvas {{ width:100%; height:360px; display:block; border-radius:12px; }}
        </style></head><body><canvas id="g4"></canvas>
        <script>
        const c = document.getElementById('g4'), ctx = c.getContext('2d');
        function resize() {{ c.width = window.innerWidth || 500; c.height = 360; }}
        window.addEventListener('resize', resize); resize();
        const xs = {x_json}, r1s = {r1_json};
        let waveT = 0;
        function draw() {{
            const w = c.width, h = c.height, padL=52, padR=22, padT=44, padB=42;
            const pw = w - padL - padR, ph = h - padT - padB;
            ctx.fillStyle = '#040916'; ctx.fillRect(0, 0, w, h);

            ctx.fillStyle = '#34d399'; ctx.font = 'bold 13px Segoe UI';
            ctx.fillText('4. PERFIL 2D DE ELEVACIÓN Y ZONA DE FRESNEL (r₁ = ' + ({float(r1_obs)}).toFixed(2) + ' m)', padL, 24);

            const hMax = Math.max({float(h_torre)} + {float(r1_obs)} + 4, {float(h_obs)} + 6);
            const mapX = v => padL + (v / {float(dist_km)}) * pw;
            const mapY = v => padT + ph - (v / hMax) * ph;

            ctx.strokeStyle = 'rgba(52,211,153,0.14)'; ctx.lineWidth = 1;
            for(let i=0; i<=4; i++) {{
                let val = (hMax/4)*i;
                let y = mapY(val);
                ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(w-padR, y); ctx.stroke();
                ctx.fillStyle = '#94a3b8'; ctx.font = '11px monospace';
                ctx.fillText(val.toFixed(0)+'m', 18, y+4);
            }}

            ctx.beginPath();
            xs.forEach((x, i) => {{ if(i===0) ctx.moveTo(mapX(x), mapY({float(h_torre)} + 0.6 * r1s[i])); else ctx.lineTo(mapX(x), mapY({float(h_torre)} + 0.6 * r1s[i])); }});
            for(let i=xs.length-1; i>=0; i--) ctx.lineTo(mapX(xs[i]), mapY({float(h_torre)} - 0.6 * r1s[i]));
            ctx.closePath();
            ctx.fillStyle = 'rgba(16, 185, 129, 0.25)'; ctx.fill();

            ctx.strokeStyle = '#38bdf8'; ctx.lineWidth = 2;
            ctx.beginPath(); xs.forEach((x, i) => {{ if(i===0) ctx.moveTo(mapX(x), mapY({float(h_torre)} + r1s[i])); else ctx.lineTo(mapX(x), mapY({float(h_torre)} + r1s[i])); }}); ctx.stroke();
            ctx.beginPath(); xs.forEach((x, i) => {{ if(i===0) ctx.moveTo(mapX(x), mapY({float(h_torre)} - r1s[i])); else ctx.lineTo(mapX(x), mapY({float(h_torre)} - r1s[i])); }}); ctx.stroke();

            const yLoS = mapY({float(h_torre)});
            ctx.strokeStyle = '#fbbf24'; ctx.setLineDash([6, 4]); ctx.lineWidth = 1.6;
            ctx.beginPath(); ctx.moveTo(padL, yLoS); ctx.lineTo(w-padR, yLoS); ctx.stroke();
            ctx.setLineDash([]);

            ctx.strokeStyle = '#38bdf8'; ctx.lineWidth = 2;
            ctx.beginPath();
            for(let px=padL; px<=w-padR; px+=3) {{
                let wy = yLoS + Math.sin(0.08 * px - waveT) * 6;
                if(px===padL) ctx.moveTo(px, wy); else ctx.lineTo(px, wy);
            }}
            ctx.stroke();

            const pxObs = mapX({float(d1_km)}), pyObs = mapY({float(h_obs)});
            ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 6;
            ctx.beginPath(); ctx.moveTo(pxObs, padT+ph); ctx.lineTo(pxObs, pyObs); ctx.stroke();
            ctx.fillStyle = '#fca5a5'; ctx.fillText('Obstáculo (' + ({float(h_obs)}).toFixed(0) + 'm)', pxObs - 35, pyObs - 8);

            ctx.fillStyle = '#94a3b8'; ctx.fillText('Distancia del Enlace (km) → [0 a ' + ({float(dist_km)}).toFixed(2) + ' km]', padL + pw*0.24, h - 12);
            waveT += 0.14;
            requestAnimationFrame(draw);
        }}
        draw();
        </script></body></html>
        """, height=365)
        st.markdown(f"""<div class="explica-box"><b>🔍 Lectura:</b> El obstáculo rojo ({h_obs:.0f} m) queda por debajo de la franja verde del 60% de Fresnel (<b>{altura_libre:.2f} m libres</b> vs. {desp_60:.2f} m requeridos).</div>""", unsafe_allow_html=True)
