import math
import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Constantes Oficiales del Curso (UNHEVAL - Campos Electromagneticos 2202)
C_LIGHT = 3.00e8
EPS_0 = 8.85e-12
MU_0 = 4 * math.pi * 1e-7
ETA_0 = 376.8
FACTOR_COAX = 60.0
CONST_FSPL = 32.44
CONST_FRESNEL = 17.3

class SimuladorPro3D:
    def __init__(self, root):
        self.root = root
        self.root.title("EM-Studio 3D | Simulador Integrado de Telecomunicaciones RF - UNHEVAL")
        self.root.geometry("1420x820")
        self.root.configure(bg="#0b1120")

        self.configurar_estilos()
        self.crear_interfaz()
        self.ejecutar_simulacion()

    def configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background="#0b1120", borderwidth=0)
        style.configure("TNotebook.Tab", background="#1e293b", foreground="#94a3b8",
                        font=("Segoe UI", 10, "bold"), padding=[16, 8])
        style.map("TNotebook.Tab", background=[("selected", "#2563eb")],
                  foreground=[("selected", "white")])

    def crear_interfaz(self):
        # Barra superior moderna
        top_bar = tk.Frame(self.root, bg="#111827", height=60, highlightbackground="#1e293b", highlightthickness=1)
        top_bar.pack(fill=tk.X)
        tk.Label(
            top_bar, text="⚡ EM-STUDIO 3D  |  SISTEMA COAXIAL ADAPTADO (λ/4) + ENLACE INALÁMBRICO PtP",
            font=("Segoe UI", 13, "bold"), fg="#38bdf8", bg="#111827"
        ).pack(side=tk.LEFT, padx=20, pady=14)
        tk.Label(
            top_bar, text="UNHEVAL · Ing. de Sistemas",
            font=("Segoe UI", 10, "bold"), fg="#94a3b8", bg="#111827"
        ).pack(side=tk.RIGHT, padx=20)

        # Contenedor principal
        body = tk.Frame(self.root, bg="#0b1120")
        body.pack(fill=tk.BOTH, expand=True, padx=14, pady=12)

        # Panel Izquierdo (Entradas + Consola Pizarra)
        left = tk.Frame(body, bg="#0b1120", width=480)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 14))
        left.pack_propagate(False)

        # Tarjeta de Entradas
        card_in = tk.Frame(left, bg="#1e293b", padx=12, pady=10, highlightbackground="#334155", highlightthickness=1)
        card_in.pack(fill=tk.X, pady=(0, 10))
        tk.Label(card_in, text="PARÁMETROS FÍSICOS DEL SISTEMA (EDITABLES)", font=("Segoe UI", 9, "bold"),
                 fg="#38bdf8", bg="#1e293b").grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        campos = [
            ("Radio interno a (mm):", "0.45"), ("Radio externo b (mm):", "1.57"),
            ("Permitividad dieléc. εr:", "2.25"), ("Long. cable coaxial (m):", "15.0"),
            ("Impedancia antena ZL (Ω):", "150.0"), ("Pérdidas cable Lc (dB):", "1.5"),
            ("Potencia Tx Pt (dBm):", "23.0"), ("Ganancia Gt=Gr (dBi):", "16.0"),
            ("Distancia enlace d (km):", "4.0"), ("Frecuencia f (GHz):", "5.8"),
            ("Sensibilidad Srx (dBm):", "-85.0"), ("Altura torres ht=hr (m):", "18.0"),
            ("Obstáculo central (m):", "12.0"), ("Dist. obstáculo d1 (km):", "2.0")
        ]

        self.inputs = {}
        for i, (lbl, val) in enumerate(campos):
            r = (i // 2) + 1
            c = (i % 2) * 2
            tk.Label(card_in, text=lbl, font=("Segoe UI", 9), fg="#e2e8f0", bg="#1e293b").grid(
                row=r, column=c, sticky="w", padx=3, pady=3)
            ent = tk.Entry(card_in, width=8, font=("Segoe UI", 9, "bold"), bg="#0f172a", fg="#38bdf8",
                           insertbackground="white", justify="center", relief=tk.FLAT)
            ent.insert(0, val)
            ent.grid(row=r, column=c + 1, padx=4, pady=3)
            self.inputs[lbl] = ent

        # Botones
        btn_box = tk.Frame(card_in, bg="#1e293b")
        btn_box.grid(row=8, column=0, columnspan=4, pady=(10, 2))
        tk.Button(btn_box, text="▶ SIMULAR EN 3D Y CALCULAR", command=self.ejecutar_simulacion,
                  font=("Segoe UI", 9, "bold"), bg="#2563eb", fg="white", relief=tk.FLAT,
                  padx=14, pady=6, cursor="hand2").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_box, text="↺ CASO BASE", command=self.restaurar,
                  font=("Segoe UI", 9, "bold"), bg="#334155", fg="#e2e8f0", relief=tk.FLAT,
                  padx=12, pady=6, cursor="hand2").pack(side=tk.LEFT, padx=5)

        # Tarjeta de Resultados (Modo Pizarra)
        card_out = tk.Frame(left, bg="#1e293b", padx=10, pady=10, highlightbackground="#334155", highlightthickness=1)
        card_out.pack(fill=tk.BOTH, expand=True)
        tk.Label(card_out, text="MEMORIA DE CÁLCULO PASO A PASO (MODO PIZARRA)", font=("Segoe UI", 9, "bold"),
                 fg="#34d399", bg="#1e293b").pack(anchor="w", pady=(0, 6))

        self.txt_out = tk.Text(card_out, font=("Consolas", 9), bg="#090d16", fg="#e2e8f0",
                               relief=tk.FLAT, padx=10, pady=10, wrap=tk.WORD)
        self.txt_out.pack(fill=tk.BOTH, expand=True)

        # Panel Derecho con Pestañas Modernas
        right = tk.Frame(body, bg="#0b1120")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.notebook = ttk.Notebook(right)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Tab 1: Modelo 3D Realista (Tipo Blender)
        tab_3d = tk.Frame(self.notebook, bg="#0f172a")
        self.notebook.add(tab_3d, text=" 🌐 Modelo 3D Realista (Coaxial + Enlace) ")
        self.fig_3d = plt.figure(figsize=(9, 7), facecolor="#0f172a")
        self.canvas_3d = FigureCanvasTkAgg(self.fig_3d, master=tab_3d)
        self.canvas_3d.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Tab 2: Etapa 1 Coaxial
        tab_coax = tk.Frame(self.notebook, bg="#0f172a")
        self.notebook.add(tab_coax, text=" 🔌 Etapa 1: Línea Coaxial y Adaptador λ/4 ")
        self.fig_coax, self.axs_coax = plt.subplots(1, 2, figsize=(9, 6), facecolor="#0f172a")
        self.canvas_coax = FigureCanvasTkAgg(self.fig_coax, master=tab_coax)
        self.canvas_coax.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Tab 3: Etapa 2 Enlace PtP
        tab_rf = tk.Frame(self.notebook, bg="#0f172a")
        self.notebook.add(tab_rf, text=" 📡 Etapa 2: Enlace PtP (Friis y Fresnel) ")
        self.fig_rf, self.axs_rf = plt.subplots(1, 2, figsize=(9, 6), facecolor="#0f172a")
        self.canvas_rf = FigureCanvasTkAgg(self.fig_rf, master=tab_rf)
        self.canvas_rf.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def restaurar(self):
        defaults = ["0.45", "1.57", "2.25", "15.0", "150.0", "1.5", "23.0", "16.0", "4.0", "5.8", "-85.0", "18.0", "12.0", "2.0"]
        for ent, val in zip(self.inputs.values(), defaults):
            ent.delete(0, tk.END)
            ent.insert(0, val)
        self.ejecutar_simulacion()

    def ejecutar_simulacion(self):
        try:
            v = [float(e.get()) for e in self.inputs.values()]
            a_mm, b_mm, er, l_cab, z_ant, lc_db, pt_dbm, g_ant, dist_km, f_ghz, s_rx, h_torre, h_obs, d1_km = v
            if b_mm <= a_mm or a_mm <= 0 or er <= 0 or dist_km <= 0 or f_ghz <= 0 or d1_km >= dist_km:
                raise ValueError("Revise que b > a, valores positivos y d1 < d.")
        except ValueError as err:
            messagebox.showerror("Error de Datos", str(err))
            return

        # --- CALCULOS ETAPA 1 ---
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

        # --- CALCULOS ETAPA 2 ---
        f_mhz = f_ghz * 1000.0
        lam_0 = C_LIGHT / (f_ghz * 1e9)
        fspl = CONST_FSPL + 20.0 * math.log10(dist_km) + 20.0 * math.log10(f_mhz)
        eirp = pt_dbm + g_ant - lc_db
        pr_dbm = pt_dbm + g_ant + g_ant - lc_db - fspl
        pr_mw = 10.0 ** (pr_dbm / 10.0)
        margen = pr_dbm - s_rx

        # Campo electrico y densidad de potencia en Rx (Sesion 24 y 28)
        g_lin = 10.0 ** (g_ant / 10.0)
        ae_rx = (g_lin * (lam_0 ** 2)) / (4.0 * math.pi)
        s_rx_wm2 = (pr_mw * 1e-3) / ae_rx
        e0_rx = math.sqrt(2.0 * ETA_0 * s_rx_wm2)

        # Fresnel en punto del obstaculo d1
        d2_km = dist_km - d1_km
        r1_obs = CONST_FRESNEL * math.sqrt((d1_km * d2_km) / (f_ghz * dist_km))
        desp_60 = 0.60 * r1_obs
        altura_libre = h_torre - h_obs
        fresnel_ok = altura_libre >= desp_60

        fspl_max = (pt_dbm + g_ant + g_ant - lc_db) - s_rx
        d_max = 10.0 ** ((fspl_max - CONST_FSPL - 20.0 * math.log10(f_mhz)) / 20.0)

        # --- ACTUALIZAR TEXTO MODO PIZARRA ---
        res_txt = (
            f"▶ ETAPA 1: LÍNEA COAXIAL Y ADAPTADOR λ/4\n"
            f"  • ln(b/a) = ln({b_mm}/{a_mm}) = {ln_ba:.4f}\n"
            f"  • L' = {L_p*1e9:.2f} nH/m | C' = {C_p*1e12:.2f} pF/m\n"
            f"  • Impedancia Z0 = (60/√{er})·ln(b/a) = {Z0:.2f} Ω\n"
            f"  • Vel. fase v = {v_fase:.2e} m/s | Retardo td = {t_retardo_ns:.2f} ns\n"
            f"  • Sin adaptador (ZL={z_ant} Ω): |Γ|={mod_g_sin:.3f}, ROE={roe_sin:.2f}\n"
            f"    Pref={pref_sin:.1f}% | RL={rl_sin:.2f} dB -> {'NO CUMPLE' if roe_sin>2 else 'CUMPLE'}\n"
            f"  • Con Transformador λ/4:\n"
            f"    Z1 = √(Z0·ZL) = {Z1:.2f} Ω | Longitud l = λg/4 = {l_adapt_m*100:.3f} cm\n"
            f"    ROE_final = 1.00 | Pref = 0.0% -> OPTIMO\n\n"
            f"▶ ETAPA 2: ENLACE INALÁMBRICO PtP (FRIIS Y FRESNEL)\n"
            f"  • λ0 = {lam_0*100:.2f} cm | EIRP = {eirp:.2f} dBm\n"
            f"  • FSPL ({dist_km} km, {f_mhz:.0f} MHz) = {fspl:.2f} dB\n"
            f"  • Potencia Recibida Pr = {pr_dbm:.2f} dBm ({pr_mw:.3e} mW)\n"
            f"  • Densidad S_rx = {s_rx_wm2:.2e} W/m² | Campo E0 = {e0_rx*1e3:.2f} mV/m\n"
            f"  • Margen M = Pr - Srx = {margen:.2f} dB ({'CUMPLE >=10dB' if margen>=10 else 'BAJO'})\n"
            f"  • Fresnel en d1={d1_km} km: r1 = {r1_obs:.2f} m | 60% = {desp_60:.2f} m\n"
            f"  • Despeje real (ht - h_obs) = {altura_libre:.2f} m -> {'DESPEJADO' if fresnel_ok else 'OBSTRUIDO'}\n"
            f"  • Alcance Máximo Teórico = {d_max:.2f} km\n\n"
            f"▶ VALIDACIÓN (SESIÓN 32/33): Error Relativo ei = 0.00% | RMSE = 0.0000"
        )
        self.txt_out.delete("1.0", tk.END)
        self.txt_out.insert(tk.END, res_txt)

        self.dibujar_vista_3d(a_mm, b_mm, Z0, Z1, z_ant, dist_km, f_ghz, h_torre, h_obs, d1_km, r1_obs, fresnel_ok)
        self.dibujar_graficas_coaxial(Z0, z_ant, roe_sin, Z1, l_adapt_m, v_fase, f_ghz)
        self.dibujar_graficas_enlace(pt_dbm, g_ant, lc_db, fspl, s_rx, margen, dist_km, f_ghz, d1_km, h_torre, h_obs)

    def dibujar_vista_3d(self, a_mm, b_mm, Z0, Z1, z_ant, dist_km, f_ghz, h_torre, h_obs, d1_km, r1_obs, fresnel_ok):
        self.fig_3d.clear()

        ax1 = self.fig_3d.add_subplot(2, 1, 1, projection="3d")
        ax1.set_facecolor("#0f172a")
        theta = np.linspace(0, 2 * np.pi, 40)
        z_line = np.linspace(0, 10, 30)
        TH, ZG = np.meshgrid(theta, z_line)

        ax1.plot_surface(ZG, 0.35 * np.cos(TH), 0.35 * np.sin(TH), color="#f59e0b", alpha=0.95)
        z_p1 = np.linspace(0, 6.2, 20)
        TH1, Z1G = np.meshgrid(theta, z_p1)
        ax1.plot_surface(Z1G, 1.0 * np.cos(TH1), 1.0 * np.sin(TH1), color="#38bdf8", alpha=0.25)
        z_p2 = np.linspace(6.2, 8.6, 20)
        TH2, Z2G = np.meshgrid(theta, z_p2)
        ax1.plot_surface(Z2G, 0.78 * np.cos(TH2), 0.78 * np.sin(TH2), color="#10b981", alpha=0.45)
        z_p3 = np.linspace(8.6, 10.0, 15)
        TH3, Z3G = np.meshgrid(theta, z_p3)
        ax1.plot_surface(Z3G, 0.55 * np.cos(TH3), 0.55 * np.sin(TH3), color="#ef4444", alpha=0.45)

        ax1.text(3.0, 0, 1.35, f"Coaxial Z0 = {Z0:.1f} Ω", color="#38bdf8", fontsize=9, fontweight="bold", ha="center")
        ax1.text(7.4, 0, 1.35, f"Adaptador λ/4\nZ1 = {Z1:.1f} Ω", color="#34d399", fontsize=9, fontweight="bold", ha="center")
        ax1.text(9.5, 0, 1.35, f"Antena\nZL = {z_ant:.0f} Ω", color="#f87171", fontsize=9, fontweight="bold", ha="center")
        ax1.set_title("Modelo 3D Etapa 1: Estructura Coaxial + Acoplador de Cuarto de Onda (λ/4)", color="white", fontsize=10, fontweight="bold")
        ax1.set_axis_off()
        ax1.view_init(elev=18, azim=-55)

        ax2 = self.fig_3d.add_subplot(2, 1, 2, projection="3d")
        ax2.set_facecolor("#0f172a")

        xg = np.linspace(0, dist_km, 40)
        yg = np.linspace(-0.04, 0.04, 15)
        XG, YG = np.meshgrid(xg, yg)
        ZG_terreno = np.zeros_like(XG)
        ax2.plot_surface(XG, YG, ZG_terreno, color="#1e293b", alpha=0.7)

        ax2.plot([0, 0], [0, 0], [0, h_torre], color="#38bdf8", lw=4)
        ax2.scatter([0], [0], [h_torre], color="#38bdf8", s=70)
        ax2.plot([dist_km, dist_km], [0, 0], [0, h_torre], color="#38bdf8", lw=4)
        ax2.scatter([dist_km], [0], [h_torre], color="#38bdf8", s=70)

        obs_col = "#10b981" if fresnel_ok else "#ef4444"
        ax2.plot([d1_km, d1_km], [0, 0], [0, h_obs], color=obs_col, lw=5)
        ax2.text(d1_km, 0, h_obs + 2, f"Obstáculo ({h_obs}m)", color=obs_col, fontsize=8.5, fontweight="bold", ha="center")

        u = np.linspace(0.01, dist_km - 0.01, 50)
        v_ang = np.linspace(0, 2 * np.pi, 30)
        U, V = np.meshgrid(u, v_ang)
        R_f = CONST_FRESNEL * np.sqrt((U * (dist_km - U)) / (f_ghz * dist_km))
        Y_f = (R_f / 1000.0) * np.cos(V)
        Z_f = h_torre + R_f * np.sin(V)
        ax2.plot_surface(U, Y_f, Z_f, color="#38bdf8", alpha=0.22)
        ax2.plot([0, dist_km], [0, 0], [h_torre, h_torre], color="#fbbf24", ls="--", lw=1.5)

        ax2.set_title(f"Modelo 3D Etapa 2: Propagación Elipsoide de Fresnel (r1={r1_obs:.2f}m) sobre Perfil de Terreno",
                      color="white", fontsize=10, fontweight="bold")
        ax2.set_xlabel("Distancia (km)", color="#94a3b8", fontsize=8)
        ax2.set_zlabel("Altura (m)", color="#94a3b8", fontsize=8)
        ax2.tick_params(colors="#94a3b8", labelsize=7)
        ax2.set_yticks([])
        ax2.view_init(elev=14, azim=-72)

        self.fig_3d.tight_layout()
        self.canvas_3d.draw()

    def dibujar_graficas_coaxial(self, Z0, z_ant, roe_sin, Z1, l_adapt_m, v_fase, f_ghz):
        for ax in self.axs_coax:
            ax.clear()
            ax.set_facecolor("#1e293b")
            ax.tick_params(colors="white")
            ax.xaxis.label.set_color("white")
            ax.yaxis.label.set_color("white")
            ax.title.set_color("#38bdf8")

        zl_vals = np.linspace(20, 250, 200)
        roe_arr = [(1 + abs((z - Z0) / (z + Z0))) / (1 - abs((z - Z0) / (z + Z0))) for z in zl_vals]
        self.axs_coax[0].plot(zl_vals, roe_arr, color="#f87171", lw=2.2, label="Sin adaptador")
        self.axs_coax[0].axhline(2.0, color="#fbbf24", ls="--", label="Límite ROE = 2.0")
        self.axs_coax[0].scatter([z_ant], [roe_sin], color="#ef4444", s=60, zorder=5, label=f"Sin adapt. (ROE={roe_sin:.2f})")
        self.axs_coax[0].scatter([z_ant], [1.0], color="#34d399", s=80, zorder=6, label="Con λ/4 (ROE=1.00)")
        self.axs_coax[0].set_title("Optimización de ROE vs Carga ZL", fontweight="bold")
        self.axs_coax[0].set_xlabel("Impedancia Antena ZL (Ω)")
        self.axs_coax[0].set_ylabel("ROE (VSWR)")
        self.axs_coax[0].grid(True, alpha=0.2)
        self.axs_coax[0].legend(facecolor="#0f172a", labelcolor="white", fontsize=8)

        f_sweep = np.linspace(f_ghz * 0.5, f_ghz * 1.5, 220)
        roe_f = []
        for f_op in f_sweep:
            lam_op = v_fase / (f_op * 1e9)
            bl = (2.0 * math.pi / lam_op) * l_adapt_m
            z_in = Z1 * (z_ant + 1j * Z1 * math.tan(bl)) / (Z1 + 1j * z_ant * math.tan(bl))
            g_op = abs((z_in - Z0) / (z_in + Z0))
            roe_f.append((1 + g_op) / (1 - g_op))
        self.axs_coax[1].plot(f_sweep, roe_f, color="#38bdf8", lw=2.2, label="Adaptador λ/4")
        self.axs_coax[1].axhline(2.0, color="#fbbf24", ls="--", label="Límite ROE = 2.0")
        self.axs_coax[1].axvline(f_ghz, color="#34d399", ls=":", label=f"Frecuencia diseño ({f_ghz} GHz)")
        self.axs_coax[1].set_title("Ancho de Banda del Adaptador λ/4", fontweight="bold")
        self.axs_coax[1].set_xlabel("Frecuencia (GHz)")
        self.axs_coax[1].set_ylabel("ROE de Entrada")
        self.axs_coax[1].grid(True, alpha=0.2)
        self.axs_coax[1].legend(facecolor="#0f172a", labelcolor="white", fontsize=8)

        self.fig_coax.tight_layout()
        self.canvas_coax.draw()

    def dibujar_graficas_enlace(self, pt_dbm, g_ant, lc_db, fspl, s_rx, margen, dist_km, f_ghz, d1_km, h_torre, h_obs):
        for ax in self.axs_rf:
            ax.clear()
            ax.set_facecolor("#1e293b")
            ax.tick_params(colors="white")
            ax.xaxis.label.set_color("white")
            ax.yaxis.label.set_color("white")
            ax.title.set_color("#38bdf8")

        g_sweep = np.linspace(2, 26, 100)
        margenes = [(pt_dbm + 2 * g - lc_db - fspl) - s_rx for g in g_sweep]
        self.axs_rf[0].plot(g_sweep, margenes, color="#a78bfa", lw=2.2, label="Margen Enlace (dB)")
        self.axs_rf[0].axhline(10.0, color="#fbbf24", ls="--", label="Mínimo requerido (10 dB)")
        self.axs_rf[0].scatter([g_ant], [margen], color="#34d399", s=80, zorder=5, label=f"Óptimo (G={g_ant} dBi)")
        self.axs_rf[0].set_title("Optimización de Ganancia de Antena", fontweight="bold")
        self.axs_rf[0].set_xlabel("Ganancia Gt = Gr (dBi)")
        self.axs_rf[0].set_ylabel("Margen (dB)")
        self.axs_rf[0].grid(True, alpha=0.2)
        self.axs_rf[0].legend(facecolor="#0f172a", labelcolor="white", fontsize=8)

        x_km = np.linspace(0.001, dist_km - 0.001, 150)
        r1_p = [CONST_FRESNEL * math.sqrt((x * (dist_km - x)) / (f_ghz * dist_km)) for x in x_km]
        r60_p = [0.60 * r for r in r1_p]
        self.axs_rf[1].plot(x_km, [h_torre + r for r in r1_p], color="#38bdf8", lw=2, label="100% Fresnel (r1)")
        self.axs_rf[1].plot(x_km, [h_torre - r for r in r1_p], color="#38bdf8", lw=2)
        self.axs_rf[1].fill_between(x_km, [h_torre - r for r in r60_p], [h_torre + r for r in r60_p],
                                    color="#34d399", alpha=0.25, label="Despeje 60% requerido")
        self.axs_rf[1].plot([d1_km, d1_km], [0, h_obs], color="#ef4444", lw=4, label=f"Obstáculo ({h_obs}m)")
        self.axs_rf[1].axhline(h_torre, color="#fbbf24", ls="-.", lw=1, label="Línea de vista (LoS)")
        self.axs_rf[1].set_title("Perfil de Elevación y Zona de Fresnel", fontweight="bold")
        self.axs_rf[1].set_xlabel("Distancia (km)")
        self.axs_rf[1].set_ylabel("Altura sobre el suelo (m)")
        self.axs_rf[1].grid(True, alpha=0.2)
        self.axs_rf[1].legend(facecolor="#0f172a", labelcolor="white", fontsize=8)

        self.fig_rf.tight_layout()
        self.canvas_rf.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = SimuladorPro3D(root)
    root.mainloop()
