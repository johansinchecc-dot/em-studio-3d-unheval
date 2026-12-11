import streamlit as st
import streamlit.components.v1 as components
def render_simulador_realidad_enlace(dist_km, f_ghz, h_torre, h_obs, r1_obs, desp_60, altura_libre, fresnel_ok, pr_dbm, margen, lluvia_mm, nombre_tx="Estación Tx", nombre_rx="Estación Rx"):
    st.subheader(f"🏙️ Gemelo Digital de Realidad Visual: {nombre_tx} – {nombre_rx}")
    st.caption("Recreación visual en perspectiva real del entorno físico, torres de celosía, obstáculo urbano y el haz electromagnético invisible en 5.8 GHz.")

    fres_flag = "true" if fresnel_ok else "false"
    col_estado = "#34d399" if fresnel_ok else "#f87171"
    txt_estado = "✅ LÍNEA DE VISTA REAL DESPEJADA" if fresnel_ok else "⚠️ OBSTRUCCIÓN FÍSICA DETECTADA"

    components.html(f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', monospace, sans-serif; }}
        body {{ background: #030712; overflow: hidden; }}
        .ar-container {{
            position: relative;
            width: 100%;
            height: 440px;
            border: 1.5px solid #38bdf8;
            border-radius: 14px;
            overflow: hidden;
            box-shadow: 0 0 30px rgba(14, 165, 233, 0.3);
        }}
        canvas {{ width: 100%; height: 440px; display: block; }}
        .ar-hud-top {{
            position: absolute; top: 12px; left: 14px; right: 14px;
            display: flex; justify-content: space-between; align-items: center;
            pointer-events: none;
        }}
        .ar-badge {{
            background: rgba(4, 11, 28, 0.85);
            border: 1px solid #38bdf8;
            color: #38bdf8;
            padding: 5px 12px;
            border-radius: 6px;
            font-size: 11.5px;
            font-weight: 800;
            letter-spacing: 1px;
        }}
        .ar-hud-bottom {{
            position: absolute; bottom: 12px; left: 14px; right: 14px;
            background: rgba(4, 11, 28, 0.88);
            border: 1px solid rgba(56, 189, 248, 0.45);
            border-radius: 8px;
            padding: 8px 14px;
            display: flex; flex-wrap: wrap; justify-content: space-between;
            color: #f8fafc; font-size: 11.5px;
        }}
    </style>
    </head>
    <body>
    <div class="ar-container">
        <div class="ar-hud-top">
            <span class="ar-badge">🎥 VISTA REALIDAD AUMENTADA (AR) · TRAYECTO GEODÉSICO {float(dist_km):.2f} KM</span>
            <span class="ar-badge" style="color:{col_estado}; border-color:{col_estado};">{txt_estado}</span>
        </div>
        <canvas id="realCanvas"></canvas>
        <div class="ar-hud-bottom">
                <span>📡 <b>Tx:</b> {nombre_tx} ({float(h_torre):.0f}m)</span>
                <span>🏢 <b>Obstáculo Real:</b> {float(h_obs):.0f}m (Libre: <b style="color:#34d399;">{float(altura_libre):.2f}m</b>)</span>
                <span>📡 <b>Rx:</b> {nombre_rx} ({float(h_torre):.0f}m)</span>
                <span>📶 <b>Señal en Antena:</b> <b style="color:#38bdf8;">{float(pr_dbm):.2f} dBm</b> (M={float(margen):.2f} dB)</span>
        </div>
    </div>

    <script>
        const c = document.getElementById('realCanvas');
        const ctx = c.getContext('2d');
        function resize() {{ c.width = c.parentElement.clientWidth || 900; c.height = 440; }}
        window.addEventListener('resize', resize); resize();

        const lluvia = {float(lluvia_mm)};
        const hTorre = {float(h_torre)};
        const hObs = {float(h_obs)};
        const fresnelOk = {fres_flag};
        const fGhz = {float(f_ghz)};

        const drops = Array.from({{length: 90}}, () => ({{
            x: Math.random() * 1400, y: Math.random() * 440,
            l: 12 + Math.random() * 12, s: 7 + Math.random() * 5
        }}));

        const clouds = [
            {{ x: 180, y: 75, r: 42, sp: 0.18 }},
            {{ x: 540, y: 62, r: 55, sp: 0.12 }},
            {{ x: 920, y: 85, r: 48, sp: 0.15 }}
        ];

        let pulse = 0, wavePhase = 0;

        function drawLatticeTower(x, baseY, heightPx, labelTop, subLabel) {{
            const topY = baseY - heightPx;
            const wBase = 24, wTop = 7;

            ctx.strokeStyle = '#cbd5e1';
            ctx.lineWidth = 2.2;
            ctx.beginPath();
            ctx.moveTo(x - wBase/2, baseY); ctx.lineTo(x - wTop/2, topY);
            ctx.moveTo(x + wBase/2, baseY); ctx.lineTo(x + wTop/2, topY);
            ctx.stroke();

            ctx.lineWidth = 1.2;
            ctx.strokeStyle = '#94a3b8';
            const tramos = 7;
            for (let i = 0; i < tramos; i++) {{
                const f1 = i / tramos, f2 = (i + 1) / tramos;
                const y1 = baseY - f1 * heightPx, y2 = baseY - f2 * heightPx;
                const hw1 = (wBase * (1 - f1) + wTop * f1) / 2;
                const hw2 = (wBase * (1 - f2) + wTop * f2) / 2;
                ctx.beginPath();
                ctx.moveTo(x - hw1, y1); ctx.lineTo(x + hw2, y2);
                ctx.moveTo(x + hw1, y1); ctx.lineTo(x - hw2, y2);
                ctx.moveTo(x - hw2, y2); ctx.lineTo(x + hw2, y2);
                ctx.stroke();
            }}

            const blink = 0.5 + 0.5 * Math.sin(pulse * 2.5);
            ctx.fillStyle = `rgba(239, 68, 68, ${{blink}})`;
            ctx.beginPath(); ctx.arc(x, topY - 6, 4.5, 0, Math.PI * 2); ctx.fill();

            ctx.fillStyle = '#f8fafc';
            ctx.strokeStyle = '#38bdf8';
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.arc(x, topY + 10, 11, 0, Math.PI * 2);
            ctx.fill(); ctx.stroke();

            ctx.fillStyle = 'rgba(4, 11, 28, 0.88)';
            ctx.strokeStyle = '#38bdf8';
            ctx.lineWidth = 1;
            ctx.fillRect(x - 72, topY - 48, 144, 34);
            ctx.strokeRect(x - 72, topY - 48, 144, 34);

            ctx.fillStyle = '#38bdf8'; ctx.font = 'bold 10.5px Segoe UI'; ctx.textAlign = 'center';
            ctx.fillText(labelTop, x, topY - 33);
            ctx.fillStyle = '#e2e8f0'; ctx.font = '10px monospace';
            ctx.fillText(subLabel, x, topY - 20);
            ctx.textAlign = 'left';
        }}

        function draw() {{
            const w = c.width, h = c.height;

            const sky = ctx.createLinearGradient(0, 0, 0, h * 0.78);
            if (lluvia > 0.05) {{
                sky.addColorStop(0, '#09111e');
                sky.addColorStop(0.6, '#16263e');
                sky.addColorStop(1, '#263b59');
            }} else {{
                sky.addColorStop(0, '#061530');
                sky.addColorStop(0.55, '#0c356a');
                sky.addColorStop(1, '#1d5b96');
            }}
            ctx.fillStyle = sky;
            ctx.fillRect(0, 0, w, h);

            if (lluvia <= 0.05) {{
                const sunG = ctx.createRadialGradient(w * 0.82, 70, 5, w * 0.82, 70, 110);
                sunG.addColorStop(0, 'rgba(253, 224, 71, 0.85)');
                sunG.addColorStop(0.3, 'rgba(251, 191, 36, 0.25)');
                sunG.addColorStop(1, 'rgba(251, 191, 36, 0)');
                ctx.fillStyle = sunG;
                ctx.beginPath(); ctx.arc(w * 0.82, 70, 110, 0, Math.PI * 2); ctx.fill();
            }}

            clouds.forEach(cl => {{
                ctx.fillStyle = lluvia > 0.05 ? 'rgba(71, 85, 105, 0.45)' : 'rgba(255, 255, 255, 0.16)';
                ctx.beginPath();
                ctx.arc(cl.x, cl.y, cl.r, 0, Math.PI * 2);
                ctx.arc(cl.x + cl.r * 0.7, cl.y + 5, cl.r * 0.8, 0, Math.PI * 2);
                ctx.arc(cl.x - cl.r * 0.7, cl.y + 8, cl.r * 0.75, 0, Math.PI * 2);
                ctx.fill();
                cl.x += cl.sp;
                if (cl.x > w + 100) cl.x = -100;
            }});

            ctx.fillStyle = '#0b192c';
            ctx.beginPath();
            ctx.moveTo(0, h * 0.75);
            ctx.lineTo(w * 0.15, h * 0.46);
            ctx.lineTo(w * 0.35, h * 0.62);
            ctx.lineTo(w * 0.55, h * 0.42);
            ctx.lineTo(w * 0.78, h * 0.58);
            ctx.lineTo(w, h * 0.45);
            ctx.lineTo(w, h); ctx.lineTo(0, h);
            ctx.closePath(); ctx.fill();

            ctx.fillStyle = '#0f2439';
            ctx.beginPath();
            ctx.moveTo(0, h * 0.78);
            ctx.lineTo(w * 0.22, h * 0.58);
            ctx.lineTo(w * 0.48, h * 0.68);
            ctx.lineTo(w * 0.72, h * 0.55);
            ctx.lineTo(w, h * 0.68);
            ctx.lineTo(w, h); ctx.lineTo(0, h);
            ctx.closePath(); ctx.fill();

            const groundY = h - 58;
            const groundGrad = ctx.createLinearGradient(0, groundY - 12, 0, h);
            groundGrad.addColorStop(0, '#13382c');
            groundGrad.addColorStop(1, '#071712');
            ctx.fillStyle = groundGrad;
            ctx.fillRect(0, groundY, w, h - groundY);

            const xTx = Math.max(115, w * 0.14);
            ctx.fillStyle = '#1e293b';
            ctx.fillRect(xTx - 48, groundY - 34, 96, 34);
            ctx.fillStyle = '#38bdf8';
            for(let wx = xTx - 38; wx <= xTx + 26; wx += 16) {{
                ctx.fillRect(wx, groundY - 26, 8, 7);
                ctx.fillRect(wx, groundY - 14, 8, 7);
            }}

            const xRx = Math.min(w - 115, w * 0.86);
            ctx.fillStyle = '#1e293b';
            ctx.fillRect(xRx - 48, groundY - 38, 96, 38);
            ctx.fillStyle = '#fbbf24';
            for(let wx = xRx - 38; wx <= xRx + 26; wx += 16) {{
                ctx.fillRect(wx, groundY - 30, 8, 7);
                ctx.fillRect(wx, groundY - 17, 8, 7);
            }}

            const xObs = (xTx + xRx) / 2;
            const escPxPorMetro = 5.2;
            const hTorrePx = Math.min(165, Math.max(55, hTorre * escPxPorMetro));
            const hObsPx = Math.min(185, Math.max(20, hObs * escPxPorMetro));

            const baseTx = groundY - 34;
            const baseRx = groundY - 38;
            const antTxY = baseTx - hTorrePx + 10;
            const antRxY = baseRx - hTorrePx + 10;

            ctx.fillStyle = '#334155';
            ctx.strokeStyle = '#ef4444';
            ctx.lineWidth = 1.5;
            ctx.fillRect(xObs - 32, groundY - hObsPx, 64, hObsPx);
            ctx.strokeRect(xObs - 32, groundY - hObsPx, 64, hObsPx);
            ctx.fillStyle = '#fca5a5';
            ctx.font = 'bold 10.5px Segoe UI';
            ctx.textAlign = 'center';
            ctx.fillText('Obstáculo (' + hObs.toFixed(0) + 'm)', xObs, groundY - hObsPx - 7);
            ctx.textAlign = 'left';

            drawLatticeTower(xTx, baseTx, hTorrePx, '{nombre_tx.upper()}', 'Torre Tx (' + hTorre.toFixed(0) + 'm)');
            drawLatticeTower(xRx, baseRx, hTorrePx, '{nombre_rx.upper()}', 'Torre Rx (' + hTorre.toFixed(0) + 'm)');

            const spanX = xRx - xTx;
            ctx.beginPath();
            for (let i = 0; i <= 80; i++) {{
                const f = i / 80;
                const px = xTx + f * spanX;
                const pyCenter = antTxY * (1 - f) + antRxY * f;
                const radY = 26 * Math.sin(f * Math.PI);
                if (i === 0) ctx.moveTo(px, pyCenter - radY); else ctx.lineTo(px, pyCenter - radY);
            }}
            for (let i = 80; i >= 0; i--) {{
                const f = i / 80;
                const px = xTx + f * spanX;
                const pyCenter = antTxY * (1 - f) + antRxY * f;
                const radY = 26 * Math.sin(f * Math.PI);
                ctx.lineTo(px, pyCenter + radY);
            }}
            ctx.closePath();
            ctx.fillStyle = fresnelOk ? 'rgba(16, 185, 129, 0.22)' : 'rgba(239, 68, 68, 0.28)';
            ctx.fill();
            ctx.strokeStyle = fresnelOk ? '#34d399' : '#f87171';
            ctx.lineWidth = 1.5;
            ctx.stroke();

            ctx.strokeStyle = '#fbbf24';
            ctx.setLineDash([6, 5]);
            ctx.lineWidth = 1.6;
            ctx.beginPath(); ctx.moveTo(xTx, antTxY); ctx.lineTo(xRx, antRxY); ctx.stroke();
            ctx.setLineDash([]);

            for (let k = 0; k < 7; k++) {{
                const prog = ((wavePhase + k * (spanX / 7)) % spanX);
                const f = prog / spanX;
                const px = xTx + prog;
                const py = antTxY * (1 - f) + antRxY * f;
                const rArc = 8 + Math.sin(f * Math.PI) * 14;

                ctx.strokeStyle = fresnelOk ? 'rgba(56, 189, 248, 0.85)' : 'rgba(248, 113, 113, 0.85)';
                ctx.lineWidth = 2.4;
                ctx.beginPath(); ctx.arc(px, py, rArc, -0.5, 0.5); ctx.stroke();
            }}

            if (lluvia > 0.05) {{
                ctx.strokeStyle = 'rgba(125, 211, 252, 0.45)';
                ctx.lineWidth = 1.3;
                drops.forEach(d => {{
                    ctx.beginPath(); ctx.moveTo(d.x, d.y); ctx.lineTo(d.x - 4, d.y + d.l); ctx.stroke();
                    d.x -= 2.2; d.y += d.s;
                    if (d.y > h) {{ d.y = -20; d.x = Math.random() * (w + 100); }}
                }});
            }}

            pulse += 0.06;
            wavePhase += 2.2 + (fGhz * 0.2);
            requestAnimationFrame(draw);
        }}
        draw();
    </script>
    </body>
    </html>
    """, height=445)
