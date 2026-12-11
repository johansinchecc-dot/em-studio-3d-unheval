import streamlit as st
import streamlit.components.v1 as components
def render_banner_aeroespacial(f_ghz, dist_km, roe_final, margen_real, fresnel_ok, api_online, temp_c, hum_pct, lluvia_mm, aten_lluvia, lat_tx=-9.9511, lon_tx=-76.2485):

    estado_ok = (roe_final <= 1.5) and (margen_real >= 10.0) and fresnel_ok
    badge_color = "#10b981" if estado_ok else "#ef4444"
    badge_texto = "ENLACE ÓPTIMO · SISTEMA NOMINAL" if estado_ok else "ALERTA DE DESADAPTACIÓN / MARGEN BAJO"
    api_txt = "ONLINE (38 ms)" if api_online else "RESILIENCIA LOCAL"

    components.html(f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        @import url('https://googleapis.com');
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ background: transparent; overflow: hidden; }}
        .cyber-banner {{
            background: linear-gradient(90deg, rgba(4, 11, 28, 0.96) 0%, rgba(12, 27, 62, 0.94) 50%, rgba(4, 11, 28, 0.96) 100%);
            border: 1.5px solid #38bdf8;
            border-radius: 12px;
            padding: 11px 18px;
            box-shadow: 0 0 24px rgba(14, 165, 233, 0.28), inset 0 0 16px rgba(56, 189, 248, 0.14);
            display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
        }}
        .status-grp {{ display: flex; align-items: center; gap: 10px; }}
        @keyframes pulseDot {{
            0%, 100% {{ transform: scale(1); opacity: 1; }}
            50% {{ transform: scale(1.35); opacity: 0.55; }}
        }}
        .dot {{
            width: 11px; height: 11px; border-radius: 50%;
            background: {badge_color}; box-shadow: 0 0 14px {badge_color};
            animation: pulseDot 1.6s infinite;
        }}
        .status-txt {{
            font-family: 'Orbitron', sans-serif; font-size: 12px; font-weight: 900;
            color: {badge_color}; letter-spacing: 1px;
        }}
        .telemetry-grp {{
            display: flex; flex-wrap: wrap; align-items: center; gap: 14px;
            font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: #e2e8f0;
        }}
        .chip {{
            background: rgba(8, 16, 36, 0.85); border: 1px solid rgba(56, 189, 248, 0.35);
            padding: 3px 9px; border-radius: 6px;
        }}
        .clock {{
            color: #38bdf8; font-weight: 800; border-color: #38bdf8;
            box-shadow: 0 0 10px rgba(56, 189, 248, 0.25);
        }}
    </style>
    </head>
    <body>
    <div class="cyber-banner">
        <div class="status-grp">
            <span class="dot"></span>
            <span class="status-txt">{badge_texto}</span>
        </div>
        <div class="telemetry-grp">
            <span class="chip">🛰️ API: <b style="color:#34d399;">{api_txt}</b></span>
            <span class="chip">📍 GPS: <b style="color:#7dd3fc;">{float(lat_tx):.4f}°, {float(lon_tx):.4f}°</b></span>
            <span class="chip">🌦️ <b>{float(temp_c):.1f}°C</b> · <b>{float(hum_pct):.0f}%</b> · <b style="color:#fbbf24;">-{float(aten_lluvia):.2f} dB</b></span>
            <span class="chip clock" id="hudClock">⏱️ --:--:-- PET</span>
        </div>
    </div>
    <script>
        function updateClock() {{
            const now = new Date();
            const fmt = new Intl.DateTimeFormat('es-PE', {{
                timeZone: 'America/Lima',
                hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false
            }});
            document.getElementById('hudClock').innerText = '⏱️ ' + fmt.format(now) + ' PET';
        }}
        updateClock();
        setInterval(updateClock, 1000);
    </script>
    </body>
    </html>
    """, height=62)

def render_analizador_espectro(f_ghz, pr_dbm, margen_real, aten_lluvia):
    st.subheader("📻 Analizador de Espectro Electromagnético en Tiempo Real (60 FPS)")
    st.caption("Simulación estilo equipo de laboratorio Rohde & Schwarz / Keysight mostrando la portadora modulada sobre el piso de ruido térmico (-95 dBm).")

    piso_ruido = -95.0
    snr_db = max(0.0, pr_dbm - piso_ruido)

    components.html(f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', monospace, sans-serif; }}
        body {{ background: #030712; overflow: hidden; }}
        .spec-box {{
            border: 1.5px solid #38bdf8;
            border-radius: 12px;
            background: #040916;
            padding: 10px 14px;
            box-shadow: 0 0 22px rgba(2, 132, 199, 0.28);
        }}
        .top-bar {{
            display: flex; justify-content: space-between; align-items: center;
            color: #38bdf8; font-size: 11.5px; font-weight: 800; margin-bottom: 6px;
        }}
        canvas {{ width: 100%; height: 240px; display: block; border-radius: 8px; background: #020611; }}
    </style>
    </head>
    <body>
    <div class="spec-box">
        <div class="top-bar">
            <span>📡 SPECTRUM ANALYZER · SPAN: 200 MHz · RBW: 100 kHz · CENTER: {float(f_ghz):.3f} GHz</span>
            <span style="color:#34d399;">PEAK: {float(pr_dbm):.2f} dBm | SNR: {float(snr_db):.2f} dB | LLUVIA: -{float(aten_lluvia):.2f} dB</span>
        </div>
        <canvas id="specCanvas"></canvas>
    </div>
    <script>
        const c = document.getElementById('specCanvas');
        const ctx = c.getContext('2d');
        function resize() {{ c.width = c.parentElement.clientWidth - 28; c.height = 240; }}
        window.addEventListener('resize', resize); resize();

        const fCenter = {float(f_ghz)};
        const prPeak = {float(pr_dbm)};
        const noiseFloor = -95.0;
        const margen = {float(margen_real)};
        let scanX = 0, tick = 0;

        function draw() {{
            const w = c.width, h = c.height;
            const padL = 48, padR = 18, padT = 20, padB = 28;
            const pw = w - padL - padR, ph = h - padT - padB;

            ctx.fillStyle = '#020611';
            ctx.fillRect(0, 0, w, h);

            // Escala vertical: -110 dBm a -20 dBm
            const dbMin = -110, dbMax = -20;
            const mapY = db => padT + ph - ((Math.max(dbMin, Math.min(dbMax, db)) - dbMin) / (dbMax - dbMin)) * ph;

            // Grilla de decibelios
            ctx.strokeStyle = 'rgba(56, 189, 248, 0.14)';
            ctx.lineWidth = 1;
            for (let db = -100; db <= -20; db += 20) {{
                const y = mapY(db);
                ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(w - padR, y); ctx.stroke();
                ctx.fillStyle = '#94a3b8'; ctx.font = '10.5px monospace';
                ctx.fillText(db + 'dBm', 4, y + 3);
            }}

            // Grilla vertical de frecuencia
            for (let i = 0; i <= 10; i++) {{
                const x = padL + (pw / 10) * i;
                ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, padT + ph); ctx.stroke();
                if (i % 2 === 0) {{
                    const fLabel = (fCenter - 0.1 + i * 0.02).toFixed(2) + 'G';
                    ctx.fillStyle = '#94a3b8';
                    ctx.fillText(fLabel, x - 16, h - 8);
                }}
            }}

            // Linea de Sensibilidad del Receptor (-85 dBm)
            const ySens = mapY(-85.0);
            ctx.strokeStyle = '#ef4444';
            ctx.setLineDash([5, 4]);
            ctx.lineWidth = 1.5;
            ctx.beginPath(); ctx.moveTo(padL, ySens); ctx.lineTo(w - padR, ySens); ctx.stroke();
            ctx.setLineDash([]);
            ctx.fillStyle = '#fca5a5'; ctx.font = 'bold 10.5px Segoe UI';
            ctx.fillText('Umbral Sensibilidad (-85 dBm)', padL + 8, ySens - 5);

            // Traza espectral en vivo (Portadora Gaussiana + Lobulos laterales + Ruido termico)
            const cx = padL + pw * 0.5;
            ctx.beginPath();
            ctx.moveTo(padL, padT + ph);
            for (let px = padL; px <= w - padR; px += 2) {{
                const dx = (px - cx) / (pw * 0.038);
                const mainLobe = Math.exp(-0.5 * dx * dx);
                const sideLobes = 0.18 * Math.exp(-0.5 * Math.pow((Math.abs(dx) - 2.6) / 0.7, 2));
                const jitter = (Math.random() - 0.5) * 2.4 + Math.sin(px * 0.15 + tick) * 1.1;

                const signalDb = noiseFloor + (prPeak - noiseFloor) * (mainLobe + sideLobes) + jitter;
                const y = mapY(signalDb);
                ctx.lineTo(px, y);
            }}
            ctx.lineTo(w - padR, padT + ph);
            ctx.closePath();

            const grad = ctx.createLinearGradient(0, padT, 0, padT + ph);
            grad.addColorStop(0, margen >= 10 ? 'rgba(16, 185, 129, 0.35)' : 'rgba(239, 68, 68, 0.35)');
            grad.addColorStop(1, 'rgba(2, 132, 199, 0.02)');
            ctx.fillStyle = grad;
            ctx.fill();

            // Linea brillante superior del espectro
            ctx.beginPath();
            for (let px = padL; px <= w - padR; px += 2) {{
                const dx = (px - cx) / (pw * 0.038);
                const mainLobe = Math.exp(-0.5 * dx * dx);
                const sideLobes = 0.18 * Math.exp(-0.5 * Math.pow((Math.abs(dx) - 2.6) / 0.7, 2));
                const jitter = (Math.random() - 0.5) * 2.2 + Math.sin(px * 0.15 + tick) * 1.0;
                const signalDb = noiseFloor + (prPeak - noiseFloor) * (mainLobe + sideLobes) + jitter;
                const y = mapY(signalDb);
                if (px === padL) ctx.moveTo(px, y); else ctx.lineTo(px, y);
            }}
            ctx.strokeStyle = margen >= 10 ? '#34d399' : '#f87171';
            ctx.lineWidth = 2.2;
            ctx.stroke();

            // Marcador pico en la cima de la portadora
            const yPeak = mapY(prPeak);
            ctx.fillStyle = '#fbbf24';
            ctx.beginPath();
            ctx.moveTo(cx, yPeak - 4); ctx.lineTo(cx - 6, yPeak - 14); ctx.lineTo(cx + 6, yPeak - 14);
            ctx.closePath(); ctx.fill();
            ctx.fillText('M1: ' + prPeak.toFixed(2) + ' dBm @ ' + fCenter.toFixed(2) + ' GHz', cx + 10, yPeak - 6);

            // Haz de barrido del analizador
            const sx = padL + (scanX % pw);
            ctx.strokeStyle = 'rgba(56, 189, 248, 0.45)';
            ctx.lineWidth = 1.5;
            ctx.beginPath(); ctx.moveTo(sx, padT); ctx.lineTo(sx, padT + ph); ctx.stroke();

            scanX += 3.2;
            tick += 0.25;
            requestAnimationFrame(draw);
        }}
        draw();
    </script>
    </body>
    </html>
    """, height=275)
