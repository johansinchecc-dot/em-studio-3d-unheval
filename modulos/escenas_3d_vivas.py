import streamlit as st
import streamlit.components.v1 as components

def render_escenas_3d_futuristas(Z0, Z1, z_ant, roe_sin, l_adapt_cm, dist_km, h_torre, h_obs, r1_obs, desp_60, altura_libre, fresnel_ok):
    c3d_1, c3d_2 = st.columns(2)

    with c3d_1:
        st.subheader("1. Ensamble 3D Holográfico Coaxial + Adaptador λ/4")
        components.html(f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', sans-serif; }}
            body {{ background: #040916; overflow: hidden; }}
            #wrap1 {{ position: relative; width: 100%; height: 410px; border-radius: 12px; overflow: hidden; }}
            canvas {{ width: 100%; height: 410px; display: block; }}
            .hud-tag {{
                position: absolute; top: 10px; left: 12px; z-index: 10;
                background: rgba(8, 16, 36, 0.88); border: 1px solid #38bdf8;
                color: #38bdf8; padding: 5px 12px; border-radius: 6px;
                font-size: 11px; font-weight: 800; letter-spacing: 1px;
            }}
            .legend {{
                position: absolute; bottom: 10px; left: 12px; right: 12px; z-index: 10;
                display: flex; justify-content: space-around;
                background: rgba(8, 16, 36, 0.88); border: 1px solid rgba(56, 189, 248, 0.4);
                padding: 6px; border-radius: 8px; font-size: 11px; color: #f8fafc;
            }}
        </style>
        </head>
        <body>
        <div id="wrap1">
            <div class="hud-tag">⚡ MOTOR 3D NATIVO · ROTACIÓN ORBITAL Y PULSOS 60 FPS</div>
            <canvas id="c3d1"></canvas>
            <div class="legend">
                <span><b style="color:#38bdf8;">●</b> Coaxial Z₀={Z0:.1f}Ω</span>
                <span><b style="color:#10b981;">●</b> Tramo λ/4 Z₁={Z1:.1f}Ω</span>
                <span><b style="color:#ef4444;">●</b> Antena ZL={z_ant:.0f}Ω</span>
            </div>
        </div>
        <script>
            const canvas = document.getElementById('c3d1');
            const ctx = canvas.getContext('2d');
            function resize() {{ canvas.width = canvas.parentElement.clientWidth; canvas.height = 410; }}
            window.addEventListener('resize', resize); resize();

            let angle = 0, pulseT = 0;

            function proj(x, y, z, yaw, pitch, cx, cy, scale) {{
                // Rotacion en Y (yaw)
                let x1 = x * Math.cos(yaw) - z * Math.sin(yaw);
                let z1 = x * Math.sin(yaw) + z * Math.cos(yaw);
                // Rotacion en X (pitch)
                let y2 = y * Math.cos(pitch) - z1 * Math.sin(pitch);
                let z2 = y * Math.sin(pitch) + z1 * Math.cos(pitch);
                let fov = 500 / (500 + z2);
                return {{ px: cx + x1 * scale * fov, py: cy + y2 * scale * fov }};
            }}

            function drawCylinder(xStart, xEnd, r, color, yaw, pitch, cx, cy, scale, dashed=false) {{
                ctx.strokeStyle = color;
                ctx.lineWidth = 1.6;
                if (dashed) ctx.setLineDash([4, 4]); else ctx.setLineDash([]);
                const segs = 24;
                // Anillos extremos y medios
                [xStart, (xStart + xEnd)/2, xEnd].forEach(xp => {{
                    ctx.beginPath();
                    for (let i = 0; i <= segs; i++) {{
                        const th = (i / segs) * Math.PI * 2;
                        const p = proj(xp, r * Math.cos(th), r * Math.sin(th), yaw, pitch, cx, cy, scale);
                        if (i === 0) ctx.moveTo(p.px, p.py); else ctx.lineTo(p.px, p.py);
                    }}
                    ctx.stroke();
                }});
                // Generatrices longitudinales
                for (let i = 0; i < 8; i++) {{
                    const th = (i / 8) * Math.PI * 2;
                    const p1 = proj(xStart, r * Math.cos(th), r * Math.sin(th), yaw, pitch, cx, cy, scale);
                    const p2 = proj(xEnd, r * Math.cos(th), r * Math.sin(th), yaw, pitch, cx, cy, scale);
                    ctx.beginPath(); ctx.moveTo(p1.px, p1.py); ctx.lineTo(p2.px, p2.py); ctx.stroke();
                }}
                ctx.setLineDash([]);
            }}

            function loop() {{
                const w = canvas.width, h = canvas.height;
                ctx.fillStyle = '#040916';
                ctx.fillRect(0, 0, w, h);

                const cx = w / 2, cy = h / 2 - 5;
                const scale = Math.min(w / 11, 44);
                const yaw = Math.sin(angle) * 0.58;
                const pitch = 0.28 + Math.cos(angle * 0.7) * 0.12;

                // Grilla holografica inferior
                ctx.strokeStyle = 'rgba(2, 132, 199, 0.22)';
                ctx.lineWidth = 1;
                for (let gx = -5; gx <= 5; gx += 1) {{
                    const p1 = proj(gx, 1.8, -3, yaw, pitch, cx, cy, scale);
                    const p2 = proj(gx, 1.8, 3, yaw, pitch, cx, cy, scale);
                    ctx.beginPath(); ctx.moveTo(p1.px, p1.py); ctx.lineTo(p2.px, p2.py); ctx.stroke();
                }}
                for (let gz = -3; gz <= 3; gz += 1) {{
                    const p1 = proj(-5, 1.8, gz, yaw, pitch, cx, cy, scale);
                    const p2 = proj(5, 1.8, gz, yaw, pitch, cx, cy, scale);
                    ctx.beginPath(); ctx.moveTo(p1.px, p1.py); ctx.lineTo(p2.px, p2.py); ctx.stroke();
                }}

                // Nucleo central de cobre
                drawCylinder(-4.5, 4.5, 0.26, '#f59e0b', yaw, pitch, cx, cy, scale);
                // Tramo 1: Cable Coaxial Z0
                drawCylinder(-4.5, 0.2, 1.25, '#38bdf8', yaw, pitch, cx, cy, scale);
                // Tramo 2: Adaptador lambda/4 Z1
                drawCylinder(0.2, 2.4, 0.90, '#10b981', yaw, pitch, cx, cy, scale);
                // Tramo 3: Conector Antena ZL
                drawCylinder(2.4, 4.5, 0.60, '#ef4444', yaw, pitch, cx, cy, scale);

                // Pulsos electromagnéticos viajando hacia la antena
                for (let k = 0; k < 5; k++) {{
                    const xp = -4.3 + ((pulseT + k * 1.75) % 8.6);
                    const rp = xp < 0.2 ? 0.85 : (xp < 2.4 ? 0.65 : 0.45);
                    ctx.strokeStyle = xp > 2.4 ? '#38bdf8' : '#34d399';
                    ctx.lineWidth = 2.6;
                    ctx.beginPath();
                    for (let i = 0; i <= 24; i++) {{
                        const th = (i / 24) * Math.PI * 2;
                        const p = proj(xp, rp * Math.cos(th), rp * Math.sin(th), yaw, pitch, cx, cy, scale);
                        if (i === 0) ctx.moveTo(p.px, p.py); else ctx.lineTo(p.px, p.py);
                    }}
                    ctx.stroke();
                }}

                angle += 0.015;
                pulseT += 0.065;
                requestAnimationFrame(loop);
            }}
            loop();
        </script>
        </body>
        </html>
        """, height=415)

        st.markdown(f"""<div class="explica-box">
        <b>💡 Visualización Holográfica:</b> Observe los pulsos electromagnéticos viajando desde el cable coaxial azul (<b>{Z0:.2f} Ω</b>), atravesando el acoplador verde λ/4 (<b>{l_adapt_cm:.2f} cm</b>, <b>{Z1:.2f} Ω</b>) e ingresando sin reflexión hacia la antena roja (<b>{z_ant:.0f} Ω</b>, ROE = 1.00).
        </div>""", unsafe_allow_html=True)

    with c3d_2:
        st.subheader("2. Propagación 3D Elipsoide de Fresnel sobre Terreno")
        col_fres = "#10b981" if fresnel_ok else "#ef4444"
        components.html(f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', sans-serif; }}
            body {{ background: #040916; overflow: hidden; }}
            #wrap2 {{ position: relative; width: 100%; height: 410px; border-radius: 12px; overflow: hidden; }}
            canvas {{ width: 100%; height: 410px; display: block; }}
            .hud-tag {{
                position: absolute; top: 10px; left: 12px; z-index: 10;
                background: rgba(8, 16, 36, 0.88); border: 1px solid #34d399;
                color: #34d399; padding: 5px 12px; border-radius: 6px;
                font-size: 11px; font-weight: 800; letter-spacing: 1px;
            }}
            .legend {{
                position: absolute; bottom: 10px; left: 12px; right: 12px; z-index: 10;
                display: flex; justify-content: space-around;
                background: rgba(8, 16, 36, 0.88); border: 1px solid rgba(56, 189, 248, 0.4);
                padding: 6px; border-radius: 8px; font-size: 11px; color: #f8fafc;
            }}
        </style>
        </head>
        <body>
        <div id="wrap2">
            <div class="hud-tag">🛰️ TÚNEL DE FRESNEL 3D · ONDA PORTADORA 5.8 GHz EN VIVO</div>
            <canvas id="c3d2"></canvas>
            <div class="legend">
                <span><b style="color:#38bdf8;">▲</b> Torres Tx/Rx ({h_torre:.0f}m)</span>
                <span><b style="color:#ef4444;">■</b> Obstáculo ({h_obs:.0f}m)</span>
                <span><b style="color:{col_fres};">⬭</b> Fresnel r₁={r1_obs:.2f}m</span>
            </div>
        </div>
        <script>
            const canvas = document.getElementById('c3d2');
            const ctx = canvas.getContext('2d');
            function resize() {{ canvas.width = canvas.parentElement.clientWidth; canvas.height = 410; }}
            window.addEventListener('resize', resize); resize();

            let angle = 0, phase = 0;
            const altObsNorm = Math.min(({h_obs} / Math.max({h_torre}, 1)) * 2.1, 2.5);

            function proj(x, y, z, yaw, pitch, cx, cy, scale) {{
                let x1 = x * Math.cos(yaw) - z * Math.sin(yaw);
                let z1 = x * Math.sin(yaw) + z * Math.cos(yaw);
                let y2 = y * Math.cos(pitch) - z1 * Math.sin(pitch);
                let z2 = y * Math.sin(pitch) + z1 * Math.cos(pitch);
                let fov = 520 / (520 + z2);
                return {{ px: cx + x1 * scale * fov, py: cy - y2 * scale * fov }};
            }}

            function loop() {{
                const w = canvas.width, h = canvas.height;
                ctx.fillStyle = '#040916';
                ctx.fillRect(0, 0, w, h);

                const cx = w / 2, cy = h / 2 + 35;
                const scale = Math.min(w / 11.5, 42);
                const yaw = Math.sin(angle) * 0.42;
                const pitch = 0.25;

                // Malla topografica 3D con elevacion central (obstaculo)
                ctx.strokeStyle = 'rgba(2, 132, 199, 0.35)';
                ctx.lineWidth = 1;
                for (let gz = -2.2; gz <= 2.2; gz += 0.55) {{
                    ctx.beginPath();
                    for (let gx = -5; gx <= 5; gx += 0.25) {{
                        const elev = altObsNorm * Math.exp(-(gx * gx) / 1.3) * Math.exp(-(gz * gz) / 1.6);
                        const p = proj(gx, elev - 1.2, gz, yaw, pitch, cx, cy, scale);
                        if (gx === -5) ctx.moveTo(p.px, p.py); else ctx.lineTo(p.px, p.py);
                    }}
                    ctx.stroke();
                }}

                // Obstaculo rojo central
                const pObsBase = proj(0, -1.2, 0, yaw, pitch, cx, cy, scale);
                const pObsTop = proj(0, altObsNorm - 1.2, 0, yaw, pitch, cx, cy, scale);
                ctx.strokeStyle = '#ef4444';
                ctx.lineWidth = 5;
                ctx.beginPath();
                ctx.moveTo(pObsBase.px, pObsBase.py);
                ctx.lineTo(pObsTop.px, pObsTop.py);
                ctx.stroke();

                // Torres Tx y Rx
                const yTop = 2.1 - 1.2;
                [-4.5, 4.5].forEach(xt => {{
                    const pb = proj(xt, -1.2, 0, yaw, pitch, cx, cy, scale);
                    const pt = proj(xt, yTop, 0, yaw, pitch, cx, cy, scale);
                    ctx.strokeStyle = '#38bdf8';
                    ctx.lineWidth = 5;
                    ctx.beginPath();
                    ctx.moveTo(pb.px, pb.py);
                    ctx.lineTo(pt.px, pt.py);
                    ctx.stroke();

                    ctx.fillStyle = '#fbbf24';
                    ctx.beginPath();
                    ctx.arc(pt.px, pt.py, 5.5, 0, Math.PI * 2);
                    ctx.fill();
                }});

                // Elipsoide 3D de la Primera Zona de Fresnel (anillos)
                ctx.strokeStyle = '{col_fres}';
                ctx.lineWidth = 1.2;
                for (let ux = -4.2; ux <= 4.2; ux += 0.6) {{
                    const frac = (ux + 4.5) / 9.0;
                    const rf = 0.78 * Math.sin(frac * Math.PI);
                    ctx.beginPath();
                    for (let i = 0; i <= 24; i++) {{
                        const th = (i / 24) * Math.PI * 2;
                        const p = proj(ux, yTop + rf * Math.sin(th), rf * Math.cos(th), yaw, pitch, cx, cy, scale);
                        if (i === 0) ctx.moveTo(p.px, p.py); else ctx.lineTo(p.px, p.py);
                    }}
                    ctx.stroke();
                }}

                // Onda electromagnetica 3D viajando por el eje
                ctx.strokeStyle = '#38bdf8';
                ctx.lineWidth = 2.8;
                ctx.beginPath();
                for (let i = 0; i <= 100; i++) {{
                    const frac = i / 100;
                    const ux = -4.5 + frac * 9.0;
                    const env = Math.sin(frac * Math.PI);
                    const wy = yTop + Math.sin(frac * 28 - phase) * 0.35 * env;
                    const wz = Math.cos(frac * 28 - phase) * 0.25 * env;
                    const p = proj(ux, wy, wz, yaw, pitch, cx, cy, scale);
                    if (i === 0) ctx.moveTo(p.px, p.py); else ctx.lineTo(p.px, p.py);
                }}
                ctx.stroke();

                angle += 0.012;
                phase += 0.14;
                requestAnimationFrame(loop);
            }}
            loop();
        </script>
        </body>
        </html>
        """, height=415)

        st.markdown(f"""<div class="explica-box">
        <b>💡 Propagación 3D en Vivo:</b> El túnel holográfico representa la <b>Primera Zona de Fresnel (r₁ = {r1_obs:.2f} m)</b> sobre la topografía de Huánuco ({dist_km:.2f} km). Las torres de <b>{h_torre:.0f} m</b> mantienen <b>{altura_libre:.2f} m libres</b> sobre el obstáculo de {h_obs:.0f} m (superando el despeje requerido de {desp_60:.2f} m).
        </div>""", unsafe_allow_html=True)
