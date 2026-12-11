import streamlit as st
import streamlit.components.v1 as components

def render_simulador_ondas_futurista(Z0, z_ant, mod_g_sin, roe_sin, f_ghz, eps_r, dist_km, g_ant, pr_dbm, margen):
    # Escalado visual dinamico vinculado a los parametros del usuario
    freq_visual = max(0.04, min(0.22, 0.08 * (f_ghz / 5.8)))
    largo_adapt_px = max(18, min(65, int(34 * (5.8 / max(f_ghz, 0.5)) * (1.5 / (eps_r ** 0.5)))))
    pot_norm = max(0.15, min(1.0, (pr_dbm + 95.0) / 50.0))

    components.html(f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', monospace, sans-serif; }}
        body {{ background: #030712; overflow: hidden; }}
        .hud-frame {{
            position: relative;
            border: 1.5px solid #38bdf8;
            border-radius: 12px;
            background: linear-gradient(180deg, #050c1f 0%, #09142e 100%);
            box-shadow: 0 0 24px rgba(14, 165, 233, 0.25), inset 0 0 18px rgba(56, 189, 248, 0.1);
            padding: 10px 14px;
        }}
        .hud-header {{
            display: flex; justify-content: space-between; align-items: center;
            margin-bottom: 6px; border-bottom: 1px solid rgba(56, 189, 248, 0.25); padding-bottom: 5px;
        }}
        .hud-title {{
            color: #38bdf8; font-size: 12.5px; font-weight: 800; letter-spacing: 1.2px;
            text-shadow: 0 0 10px rgba(56, 189, 248, 0.6);
        }}
        .hud-telemetry {{
            color: #34d399; font-size: 11px; font-weight: 700;
            background: rgba(16, 185, 129, 0.12); border: 1px solid rgba(16, 185, 129, 0.4);
            padding: 2px 10px; border-radius: 4px;
        }}
        canvas {{ width: 100%; height: 175px; display: block; border-radius: 8px; background: #030816; }}
    </style>
    </head>
    <body>
    <div class="hud-frame">
        <div class="hud-header">
            <span class="hud-title">⚡ OSCILOSCOPIO DE PROPAGACIÓN Y REFLEXIÓN EN TIEMPO REAL (60 FPS)</span>
            <span class="hud-telemetry">f = {float(f_ghz):.2f} GHz · d = {float(dist_km):.2f} km · G = {float(g_ant):.1f} dBi · Pr = {float(pr_dbm):.2f} dBm</span>
        </div>
        <canvas id="waveHud"></canvas>
    </div>
    <script>
        const c = document.getElementById('waveHud');
        const ctx = c.getContext('2d');
        function resize() {{ c.width = c.parentElement.clientWidth - 28; c.height = 175; }}
        window.addEventListener('resize', resize); resize();

        let t = 0, scanX = 0;
        const gamma = {float(mod_g_sin)};
        const roeSin = {float(roe_sin)};
        const kWave = {float(freq_visual)};
        const lAdapt = {int(largo_adapt_px)};
        const potNorm = {float(pot_norm)};
        const fGhz = {float(f_ghz)};
        const distKm = {float(dist_km)};
        const zAnt = {float(z_ant)};
        const z0 = {float(Z0)};

        function drawGrid(w, h) {{
            ctx.strokeStyle = 'rgba(56, 189, 248, 0.08)';
            ctx.lineWidth = 1;
            for (let x = 0; x < w; x += 35) {{
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke();
            }}
            for (let y = 0; y < h; y += 28) {{
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
            }}
            // Linea divisoria central HUD
            ctx.strokeStyle = 'rgba(56, 189, 248, 0.25)';
            ctx.setLineDash([4, 4]);
            ctx.beginPath(); ctx.moveTo(10, h / 2); ctx.lineTo(w - 10, h / 2); ctx.stroke();
            ctx.setLineDash([]);
        }}

        function drawNode(x, y, label, color) {{
            ctx.fillStyle = 'rgba(8, 16, 36, 0.9)';
            ctx.strokeStyle = color;
            ctx.lineWidth = 1.8;
            ctx.beginPath();
            ctx.roundRect(x - 24, y - 12, 48, 24, 5);
            ctx.fill(); ctx.stroke();
            ctx.fillStyle = color;
            ctx.font = 'bold 10px monospace';
            ctx.textAlign = 'center';
            ctx.fillText(label, x, y + 3.5);
            ctx.textAlign = 'left';
        }}

        function draw() {{
            const w = c.width, h = c.height;
            ctx.fillStyle = '#030816';
            ctx.fillRect(0, 0, w, h);
            drawGrid(w, h);

            const y1 = 48, y2 = 134;
            const xTx = 42, xAnt = w * 0.43, xRx = w - 42;
            const aireDist = xRx - xAnt;

            // --- CANAL 1: SIN ADAPTADOR (ONDA ESTACIONARIA + REBOTE) ---
            ctx.fillStyle = '#f87171'; ctx.font = 'bold 11px Segoe UI';
            ctx.fillText('CANAL A · SIN ADAPTADOR (Z₀=' + z0.toFixed(1) + 'Ω → ZL=' + zAnt.toFixed(0) + 'Ω | ROE=' + roeSin.toFixed(2) + ' | Rebote=' + (gamma*gamma*100).toFixed(0) + '%)', 14, 17);

            // Guia coaxial 1
            ctx.strokeStyle = 'rgba(244, 63, 94, 0.22)'; ctx.lineWidth = 12;
            ctx.beginPath(); ctx.moveTo(xTx + 24, y1); ctx.lineTo(xAnt, y1); ctx.stroke();

            // Onda incidente + reflejada con brillo neon
            ctx.shadowColor = '#f43f5e'; ctx.shadowBlur = 8;
            ctx.strokeStyle = '#fb7185'; ctx.lineWidth = 2.3;
            ctx.beginPath();
            for (let x = xTx + 24; x <= xAnt; x += 2.5) {{
                const inc = Math.sin(kWave * x - t);
                const ref = gamma * Math.sin(kWave * x + t);
                const y = y1 + (inc + ref) * 11;
                if (x === xTx + 24) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            }}
            ctx.stroke();
            ctx.shadowBlur = 0;

            // Frentes de onda debiles en el aire
            const numArcs = Math.max(3, Math.min(7, Math.round(distKm)));
            for (let i = 0; i < numArcs; i++) {{
                const prog = ((t * (14 + fGhz) + i * (aireDist / numArcs)) % aireDist);
                const px = xAnt + prog;
                const alpha = Math.max(0.08, (1 - prog / aireDist) * (1 - gamma * gamma) * potNorm);
                ctx.strokeStyle = `rgba(248, 113, 113, ${{alpha}})`;
                ctx.lineWidth = 1.8;
                ctx.beginPath(); ctx.arc(px, y1, 11, -0.55, 0.55); ctx.stroke();
            }}

            // --- CANAL 2: CON TRANSFORMADOR LAMBDA/4 (FLUJO OPTIMO 100%) ---
            ctx.fillStyle = '#34d399'; ctx.font = 'bold 11px Segoe UI';
            ctx.fillText('CANAL B · CON ACOPLADOR λ/4 (ROE = 1.00 → 100% Transferencia Óptima en ' + fGhz.toFixed(2) + ' GHz)', 14, 102);

            // Guia coaxial 2 + tramo adaptador verde dinamico
            ctx.strokeStyle = 'rgba(56, 189, 248, 0.22)'; ctx.lineWidth = 12;
            ctx.beginPath(); ctx.moveTo(xTx + 24, y2); ctx.lineTo(xAnt - lAdapt, y2); ctx.stroke();

            ctx.shadowColor = '#10b981'; ctx.shadowBlur = 10;
            ctx.strokeStyle = '#10b981'; ctx.lineWidth = 14;
            ctx.beginPath(); ctx.moveTo(xAnt - lAdapt, y2); ctx.lineTo(xAnt, y2); ctx.stroke();
            ctx.shadowBlur = 0;

            // Onda viajera pura sin rebote
            ctx.shadowColor = '#38bdf8'; ctx.shadowBlur = 8;
            ctx.strokeStyle = '#38bdf8'; ctx.lineWidth = 2.5;
            ctx.beginPath();
            for (let x = xTx + 24; x <= xAnt; x += 2.5) {{
                const y = y2 + Math.sin(kWave * x - t) * 12;
                if (x === xTx + 24) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            }}
            ctx.stroke();
            ctx.shadowBlur = 0;

            // Frentes de onda RF potentes + fotones viajando hacia Rx
            for (let i = 0; i < numArcs + 1; i++) {{
                const prog = ((t * (18 + fGhz * 1.4) + i * (aireDist / (numArcs + 1))) % aireDist);
                const px = xAnt + prog;
                const alpha = Math.max(0.2, (1 - (prog / aireDist) * 0.6) * potNorm);
                ctx.strokeStyle = `rgba(52, 211, 153, ${{alpha}})`;
                ctx.lineWidth = 2.4;
                ctx.beginPath(); ctx.arc(px, y2, 13, -0.6, 0.6); ctx.stroke();

                // Particula fotonica central
                ctx.fillStyle = `rgba(125, 211, 252, ${{alpha}})`;
                ctx.beginPath(); ctx.arc(px + 12, y2, 2.5, 0, Math.PI * 2); ctx.fill();
            }}

            // Nodos Tx, Antena y Rx estilizados
            [y1, y2].forEach((y, idx) => {{
                drawNode(xTx, y, 'TX', '#38bdf8');
                // Punto de alimentacion de antena
                ctx.fillStyle = idx === 0 ? '#ef4444' : '#fbbf24';
                ctx.beginPath(); ctx.arc(xAnt, y, 6.5, 0, Math.PI * 2); ctx.fill();
                drawNode(xRx, y, 'RX', idx === 0 ? '#f87171' : '#34d399');
            }});

            // Linea escaner laser HUD
            const sx = (scanX % w);
            ctx.strokeStyle = 'rgba(56, 189, 248, 0.18)';
            ctx.lineWidth = 2;
            ctx.beginPath(); ctx.moveTo(sx, 0); ctx.lineTo(sx, h); ctx.stroke();

            t += 0.11 + (fGhz * 0.008);
            scanX += 1.6;
            requestAnimationFrame(draw);
        }}
        draw();
    </script>
    </body>
    </html>
    """, height=225)
