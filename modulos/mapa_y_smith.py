import numpy as np
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go

def render_mapa_geografico(lat_tx, lon_tx, lat_rx, lon_rx, dist_km, margen, fresnel_ok, nombre_tx="Estación Tx", nombre_rx="Estación Rx"):
    st.subheader(f"🗺️ Mapa Satelital: {nombre_tx} → {nombre_rx}")
    st.caption(f"Trayecto geodésico real de radiofrecuencia ({dist_km:.2f} km).")

    lat_mid = (lat_tx + lat_rx) / 2.0
    lon_mid = (lon_tx + lon_rx) / 2.0
    color_enlace = "#10b981" if (margen >= 10.0 and fresnel_ok) else "#ef4444"

    # Zoom automatico segun la distancia para que ambas torres siempre se vean
    if dist_km < 1.5:
        zoom_auto = 14.2
    elif dist_km < 6.0:
        zoom_auto = 12.2
    elif dist_km < 25.0:
        zoom_auto = 10.0
    elif dist_km < 80.0:
        zoom_auto = 8.4
    else:
        zoom_auto = 6.8

    fig_map = go.Figure()

    fig_map.add_trace(go.Scattermap(
        lat=[lat_tx, lat_rx], lon=[lon_tx, lon_rx],
        mode="lines", line=dict(width=10, color="rgba(56, 189, 248, 0.28)"),
        showlegend=False
    ))

    fig_map.add_trace(go.Scattermap(
        lat=[lat_tx, lat_rx], lon=[lon_tx, lon_rx],
        mode="lines", line=dict(width=4, color=color_enlace),
        name=f"Enlace ({dist_km:.2f} km)"
    ))

    fig_map.add_trace(go.Scattermap(
        lat=[lat_tx, lat_rx], lon=[lon_tx, lon_rx],
        mode="markers+text",
        marker=dict(size=15, color=["#38bdf8", "#f59e0b"]),
        text=[f"📡 Tx: {nombre_tx}", f"📡 Rx: {nombre_rx}"],
        textposition="top center",
        textfont=dict(size=13, color="#ffffff"),
        name="Estaciones RF"
    ))

    fig_map.update_layout(
        map=dict(style="carto-darkmatter", center=dict(lat=lat_mid, lon=lon_mid), zoom=zoom_auto),
        paper_bgcolor="#040916",
        font=dict(color="#f8fafc"),
        margin=dict(l=0, r=0, t=10, b=0),
        height=430,
        legend=dict(orientation="h", yanchor="bottom", y=0.02, xanchor="left", x=0.02, bgcolor="rgba(8,16,36,0.85)")
    )
    st.plotly_chart(fig_map, width="stretch")


def render_carta_smith(Z0, z_ant, Z1):
    st.subheader("🎯 Carta de Smith Holográfica: Adaptación λ/4 en Vivo")
    st.caption("Observe el fasor viajando 180° por el acoplador λ/4 desde la carga desadaptada (ZL) hasta el centro perfecto (Γ = 0).")

    gamma_L = (z_ant - Z0) / (z_ant + Z0)
    gamma_en_Z1 = (z_ant - Z1) / (z_ant + Z1)

    pts_x, pts_y = [], []
    for phi in np.linspace(0, np.pi, 90):
        g_rot = gamma_en_Z1 * np.exp(-1j * phi)
        z_real = ((1 + g_rot) / (1 - g_rot)) * Z1
        g_vista_Z0 = (z_real - Z0) / (z_real + Z0)
        pts_x.append(round(float(g_vista_Z0.real), 4))
        pts_y.append(round(float(g_vista_Z0.imag), 4))

    components.html(f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', sans-serif; }}
        body {{ background: #040916; overflow: hidden; }}
        #wrapS {{ position: relative; width: 100%; height: 430px; border-radius: 12px; overflow: hidden; }}
        canvas {{ width: 100%; height: 430px; display: block; }}
        .hud {{
            position: absolute; top: 10px; left: 12px;
            background: rgba(8, 16, 36, 0.88); border: 1px solid #38bdf8;
            color: #38bdf8; padding: 4px 12px; border-radius: 6px;
            font-size: 11px; font-weight: 800; letter-spacing: 1px;
        }}
        .leg {{
            position: absolute; bottom: 10px; left: 12px; right: 12px;
            display: flex; justify-content: space-around;
            background: rgba(8, 16, 36, 0.88); border: 1px solid rgba(56, 189, 248, 0.4);
            padding: 6px; border-radius: 8px; font-size: 11px; color: #f8fafc;
        }}
    </style>
    </head>
    <body>
    <div id="wrapS">
        <div class="hud">⚡ RADAR DE IMPEDANCIA · ROTACIÓN λ/4 EN VIVO</div>
        <canvas id="smithCanvas"></canvas>
        <div class="leg">
            <span><b style="color:#ef4444;">●</b> Carga ZL={z_ant:.0f}Ω (|Γ|={abs(gamma_L):.2f})</span>
            <span><b style="color:#fbbf24;">--</b> Trayectoria λ/4</span>
            <span><b style="color:#10b981;">◆</b> Centro Z₀={Z0:.1f}Ω (ROE=1.00)</span>
        </div>
    </div>
    <script>
        const c = document.getElementById('smithCanvas');
        const ctx = c.getContext('2d');
        function resize() {{ c.width = c.parentElement.clientWidth; c.height = 430; }}
        window.addEventListener('resize', resize); resize();

        const arcX = {pts_x};
        const arcY = {pts_y};
        let step = 0, radarAngle = 0;

        function draw() {{
            const w = c.width, h = c.height;
            ctx.fillStyle = '#040916';
            ctx.fillRect(0, 0, w, h);

            const cx = w / 2, cy = h / 2 - 5;
            const R = Math.min(w, h) * 0.37;

            const grad = ctx.createRadialGradient(cx, cy, 5, cx, cy, R);
            grad.addColorStop(0, 'rgba(16, 185, 129, 0.12)');
            grad.addColorStop(1, 'rgba(2, 132, 199, 0.03)');
            ctx.fillStyle = grad;
            ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fill();

            [0, 0.5, 1.0, 2.0].forEach(r => {{
                const rx = (r / (1 + r)) * R;
                const rr = (1 / (1 + r)) * R;
                ctx.strokeStyle = r === 0 ? '#38bdf8' : 'rgba(56, 189, 248, 0.25)';
                ctx.lineWidth = r === 0 ? 2 : 1;
                ctx.beginPath(); ctx.arc(cx + rx, cy, rr, 0, Math.PI * 2); ctx.stroke();
            }});

            [-1.5, -0.7, 0.7, 1.5].forEach(x => {{
                ctx.save();
                ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.clip();
                const rr = (1 / Math.abs(x)) * R;
                const ry = -(1 / x) * R;
                ctx.strokeStyle = 'rgba(56, 189, 248, 0.16)';
                ctx.setLineDash([3, 3]);
                ctx.beginPath(); ctx.arc(cx + R, cy + ry, rr, 0, Math.PI * 2); ctx.stroke();
                ctx.restore();
            }});

            ctx.strokeStyle = 'rgba(148, 163, 184, 0.35)';
            ctx.lineWidth = 1;
            ctx.beginPath(); ctx.moveTo(cx - R, cy); ctx.lineTo(cx + R, cy); ctx.stroke();

            ctx.strokeStyle = '#fbbf24';
            ctx.lineWidth = 2.5;
            ctx.setLineDash([5, 5]);
            ctx.beginPath();
            for (let i = 0; i < arcX.length; i++) {{
                const px = cx + arcX[i] * R;
                const py = cy - arcY[i] * R;
                if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
            }}
            ctx.stroke();
            ctx.setLineDash([]);

            const xStart = cx + arcX[0] * R, yStart = cy - arcY[0] * R;
            ctx.fillStyle = '#ef4444';
            ctx.beginPath(); ctx.arc(xStart, yStart, 6.5, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = '#fca5a5'; ctx.font = 'bold 11px Segoe UI';
            ctx.fillText('ZL={z_ant:.0f}Ω', xStart - 18, yStart - 12);

            const pulseR = 7 + Math.sin(radarAngle * 3) * 4;
            ctx.strokeStyle = 'rgba(16, 185, 129, 0.6)';
            ctx.lineWidth = 2;
            ctx.beginPath(); ctx.arc(cx, cy, pulseR, 0, Math.PI * 2); ctx.stroke();
            ctx.fillStyle = '#10b981';
            ctx.beginPath(); ctx.arc(cx, cy, 6, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = '#6ee7b7';
            ctx.fillText('Z₀={Z0:.1f}Ω', cx - 26, cy + 20);

            const idx = Math.floor(step) % arcX.length;
            const curX = cx + arcX[idx] * R;
            const curY = cy - arcY[idx] * R;
            ctx.fillStyle = '#ffffff';
            ctx.shadowColor = '#38bdf8'; ctx.shadowBlur = 12;
            ctx.beginPath(); ctx.arc(curX, curY, 5, 0, Math.PI * 2); ctx.fill();
            ctx.shadowBlur = 0;

            step += 0.65;
            radarAngle += 0.04;
            requestAnimationFrame(draw);
        }}
        draw();
    </script>
    </body>
    </html>
    """, height=435)
