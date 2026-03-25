"""
Aplicación principal - Óptica Pro
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.database import init_database, estadisticas_dashboard, alertas_bajo_stock
from modules.pacientes_view import PacientesFrame
from modules.ventas_view import VentasFrame
from modules.inventario_view import InventarioFrame
from modules.recetas_view import RecetasFrame

# ─── Colores y estilos ────────────────────────────────────────────────────────
COLORS = {
    "bg_dark":       "#0D2B2E",
    "bg_panel":      "#0F3538",
    "bg_card":       "#144045",
    "bg_input":      "#1A4F55",
    "accent":        "#00BCD4",
    "accent2":       "#0097A7",
    "accent_green":  "#00E5A0",
    "accent_orange": "#FF8C42",
    "accent_red":    "#FF4D6D",
    "text_primary":  "#E0F7FA",
    "text_secondary":"#80CBC4",
    "text_muted":    "#4A8C8C",
    "border":        "#1A4F55",
    "nav_active":    "#00BCD4",
    "nav_hover":     "#1A4F55",
    "white":         "#FFFFFF",
    "yellow":        "#FFD166",
}

FONT_TITLE  = ("Segoe UI", 22, "bold")
FONT_H1     = ("Segoe UI", 16, "bold")
FONT_H2     = ("Segoe UI", 13, "bold")
FONT_BODY   = ("Segoe UI", 11)
FONT_SMALL  = ("Segoe UI", 9)
FONT_MONO   = ("Consolas", 10)


def apply_theme(root):
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".", background=COLORS["bg_dark"], foreground=COLORS["text_primary"],
                    font=FONT_BODY, borderwidth=0, relief="flat")

    style.configure("TFrame", background=COLORS["bg_dark"])
    style.configure("Card.TFrame", background=COLORS["bg_card"])
    style.configure("Panel.TFrame", background=COLORS["bg_panel"])

    style.configure("TLabel", background=COLORS["bg_dark"], foreground=COLORS["text_primary"],
                    font=FONT_BODY)
    style.configure("Title.TLabel", font=FONT_TITLE, foreground=COLORS["accent"])
    style.configure("H1.TLabel", font=FONT_H1, foreground=COLORS["text_primary"])
    style.configure("H2.TLabel", font=FONT_H2, foreground=COLORS["accent"])
    style.configure("Muted.TLabel", foreground=COLORS["text_secondary"])
    style.configure("Card.TLabel", background=COLORS["bg_card"], foreground=COLORS["text_primary"])
    style.configure("Panel.TLabel", background=COLORS["bg_panel"], foreground=COLORS["text_primary"])

    style.configure("TEntry",
                    fieldbackground=COLORS["bg_input"],
                    foreground=COLORS["text_primary"],
                    insertcolor=COLORS["accent"],
                    borderwidth=1, relief="flat", padding=6)
    style.map("TEntry", bordercolor=[("focus", COLORS["accent"]), ("!focus", COLORS["border"])])

    style.configure("TCombobox",
                    fieldbackground=COLORS["bg_input"],
                    background=COLORS["bg_input"],
                    foreground=COLORS["text_primary"],
                    arrowcolor=COLORS["accent"],
                    borderwidth=1, relief="flat", padding=6)
    style.map("TCombobox",
              fieldbackground=[("readonly", COLORS["bg_input"])],
              selectbackground=[("readonly", COLORS["bg_input"])],
              selectforeground=[("readonly", COLORS["text_primary"])])

    style.configure("Accent.TButton",
                    background=COLORS["accent2"],
                    foreground=COLORS["white"],
                    font=("Segoe UI", 10, "bold"),
                    padding=(14, 8), relief="flat", borderwidth=0)
    style.map("Accent.TButton",
              background=[("active", COLORS["accent"]), ("pressed", COLORS["accent2"])])

    style.configure("Success.TButton",
                    background="#006644",
                    foreground=COLORS["white"],
                    font=("Segoe UI", 10, "bold"),
                    padding=(14, 8), relief="flat")
    style.map("Success.TButton",
              background=[("active", COLORS["accent_green"])])

    style.configure("Danger.TButton",
                    background="#7A1530",
                    foreground=COLORS["white"],
                    font=("Segoe UI", 10, "bold"),
                    padding=(14, 8), relief="flat")
    style.map("Danger.TButton",
              background=[("active", COLORS["accent_red"])])

    style.configure("TNotebook", background=COLORS["bg_panel"], borderwidth=0, tabmargins=0)
    style.configure("TNotebook.Tab",
                    background=COLORS["bg_card"],
                    foreground=COLORS["text_secondary"],
                    padding=(16, 8), font=("Segoe UI", 10))
    style.map("TNotebook.Tab",
              background=[("selected", COLORS["bg_dark"])],
              foreground=[("selected", COLORS["accent"])])

    # Treeview
    style.configure("Treeview",
                    background=COLORS["bg_card"],
                    foreground=COLORS["text_primary"],
                    fieldbackground=COLORS["bg_card"],
                    rowheight=32, font=FONT_BODY, borderwidth=0)
    style.configure("Treeview.Heading",
                    background=COLORS["bg_panel"],
                    foreground=COLORS["accent"],
                    font=("Segoe UI", 10, "bold"),
                    relief="flat", padding=8)
    style.map("Treeview",
              background=[("selected", COLORS["accent2"])],
              foreground=[("selected", COLORS["white"])])

    style.configure("TScrollbar",
                    background=COLORS["bg_panel"],
                    troughcolor=COLORS["bg_dark"],
                    arrowcolor=COLORS["text_muted"],
                    relief="flat", borderwidth=0)

    style.configure("TLabelframe",
                    background=COLORS["bg_card"],
                    foreground=COLORS["accent"],
                    bordercolor=COLORS["border"],
                    relief="solid", borderwidth=1)
    style.configure("TLabelframe.Label",
                    background=COLORS["bg_card"],
                    foreground=COLORS["accent"],
                    font=("Segoe UI", 10, "bold"))

    style.configure("TSeparator", background=COLORS["border"])


class OpticaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Óptica Plus+  Sistema de Gestión")
        self.geometry("1280x800")
        self.minsize(1280, 750)
        self.state("zoomed")
        self.configure(bg=COLORS["bg_dark"])

        # Icono (si existe)
        try:
            self.iconbitmap(os.path.join(os.path.dirname(__file__), "..", "assets", "icon.ico"))
        except Exception:
            pass

        init_database()
        apply_theme(self)

        self._current_frame = None
        self._build_layout()
        self._show_dashboard()

    def _build_layout(self):
        """Construye la estructura principal: sidebar + contenido."""
        # ── Sidebar ──────────────────────────────────────────────────────────
        self.sidebar = tk.Frame(self, bg=COLORS["bg_panel"], width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo / título
        logo_frame = tk.Frame(self.sidebar, bg=COLORS["bg_panel"], pady=20)
        logo_frame.pack(fill="x")
        tk.Label(logo_frame, text="👁", font=("Segoe UI", 28),
                 bg=COLORS["bg_panel"], fg=COLORS["accent"]).pack()
        tk.Label(logo_frame, text="ÓPTICA PLUS +", font=("Segoe UI", 13, "bold"),
                 bg=COLORS["bg_panel"], fg=COLORS["accent"]).pack()
        tk.Label(logo_frame, text="Sistema de Gestión",
                 font=("Segoe UI", 8), bg=COLORS["bg_panel"],
                 fg=COLORS["text_muted"]).pack()
        tk.Label(logo_frame, text="De : BERTHA CAROLINA DAVALOS M.", font=("Segoe UI", 9, "bold"),
                 bg=COLORS["bg_panel"], fg=COLORS["accent"]).pack()

        tk.Frame(self.sidebar, bg=COLORS["border"], height=1).pack(fill="x", padx=16, pady=8)

        # Navegación
        nav_items = [
            ("🏠", "Panel Principal",   self._show_dashboard),
            ("👥", "Pacientes",   self._show_pacientes),
            ("📋", "Recetas",     self._show_recetas),
            ("💰", "Ventas",      self._show_ventas),
            ("📦", "Inventario",  self._show_inventario),
        ]
        self.nav_buttons = {}
        self._active_nav = None

        for icon, label, cmd in nav_items:
            btn = tk.Button(
                self.sidebar,
                text=f"  {icon}  {label}",
                anchor="w",
                font=("Segoe UI", 11),
                bg=COLORS["bg_panel"], fg=COLORS["text_secondary"],
                activebackground=COLORS["nav_hover"],
                activeforeground=COLORS["accent"],
                relief="flat", bd=0,
                cursor="hand2", pady=12, padx=20,
                command=lambda c=cmd, l=label: self._nav_click(l, c)
            )
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=COLORS["nav_hover"], fg=COLORS["text_primary"]))
            btn.bind("<Leave>", lambda e, b=btn, l=label: b.config(
                bg=COLORS["accent2"] if self._active_nav == l else COLORS["bg_panel"],
                fg=COLORS["white"] if self._active_nav == l else COLORS["text_secondary"]
            ))
            self.nav_buttons[label] = btn

        # Alerta stock en sidebar
        tk.Frame(self.sidebar, bg=COLORS["border"], height=1).pack(fill="x", padx=16, pady=8)
        self.alert_label = tk.Label(self.sidebar, text="",
                                    font=("Segoe UI", 9),
                                    bg=COLORS["bg_panel"], fg=COLORS["accent_red"],
                                    wraplength=180, justify="left")
        self.alert_label.pack(padx=16, pady=4, anchor="w")

        # ── Área de contenido ─────────────────────────────────────────────────
        self.content = tk.Frame(self, bg=COLORS["bg_dark"])
        self.content.pack(side="right", fill="both", expand=True)

        self._update_alerts()

    def _nav_click(self, label, cmd):
        for lbl, btn in self.nav_buttons.items():
            if lbl == label:
                btn.config(bg=COLORS["accent2"], fg=COLORS["white"])
            else:
                btn.config(bg=COLORS["bg_panel"], fg=COLORS["text_secondary"])
        self._active_nav = label
        cmd()

    def _update_alerts(self):
        alerts = alertas_bajo_stock()
        if alerts:
            self.alert_label.config(text=f"⚠ {len(alerts)} producto(s) con bajo stock")
        else:
            self.alert_label.config(text="✓ Stock en buen nivel")

    def _show_frame(self, FrameClass, *args, **kwargs):
        if self._current_frame:
            self._current_frame.destroy()
        self._current_frame = FrameClass(self.content, self, *args, **kwargs)
        self._current_frame.pack(fill="both", expand=True)
        self._update_alerts()

    def _show_dashboard(self):
        self._nav_click("Dashboard", lambda: None)
        if self._current_frame:
            self._current_frame.destroy()
        self._current_frame = DashboardFrame(self.content, self)
        self._current_frame.pack(fill="both", expand=True)
        self._update_alerts()

    def _show_pacientes(self):
        self._show_frame(PacientesFrame)

    def _show_recetas(self):
        self._show_frame(RecetasFrame)

    def _show_ventas(self):
        self._show_frame(VentasFrame)

    def _show_inventario(self):
        self._show_frame(InventarioFrame)

    def navigate(self, dest):
        routes = {
            "pacientes":  self._show_pacientes,
            "recetas":    self._show_recetas,
            "ventas":     self._show_ventas,
            "inventario": self._show_inventario,
            "dashboard":  self._show_dashboard,
        }
        if dest in routes:
            routes[dest]()


# ─── Dashboard ────────────────────────────────────────────────────────────────

class DashboardFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_dark"])
        self.app = app
        self._build()

    def _build(self):
        stats = estadisticas_dashboard()
        alerts = alertas_bajo_stock()

        # Header
        header = tk.Frame(self, bg=COLORS["bg_dark"], padx=32, pady=20)
        header.pack(fill="x")
        tk.Label(header, text="Panel Principal", font=FONT_TITLE,
                 bg=COLORS["bg_dark"], fg=COLORS["accent"]).pack(anchor="w")
        from datetime import datetime

        dias = ["Lunes", "Martes", "Miércoles", "Jueves",
                "Viernes", "Sábado", "Domingo"]
        meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
                 "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
        hoy = datetime.now()
        fecha_es = f"📅  {dias[hoy.weekday()]}, {hoy.day} de {meses[hoy.month - 1]} de {hoy.year}"
        tk.Label(header, text=fecha_es,
                 font=FONT_BODY, bg=COLORS["bg_dark"],
                 fg=COLORS["text_secondary"]).pack(anchor="w")

        tk.Button(header, text="🔄 Actualizar",
                  font=("Segoe UI", 10),
                  bg=COLORS["accent2"], fg=COLORS["white"],
                  relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
                  command=lambda: self.app._show_dashboard()).pack(anchor="w", pady=8)

        # KPIs
        kpi_frame = tk.Frame(self, bg=COLORS["bg_dark"], padx=32)
        kpi_frame.pack(fill="x", pady=8)

        ganancia = stats.get("ganancia_hoy", 0)
        ganancia_color = COLORS["accent_green"] if ganancia >= 0 else COLORS["accent_red"]

        kpis = [
            ("👥", "Pacientes",        str(stats["total_pacientes"]),  COLORS["accent"]),
            ("💰", "Ventas del Mes",   f"S/ {stats['ventas_mes']:.2f}", COLORS["accent_green"]),
            ("⏳", "Pendientes",       str(stats["ventas_pendientes"]), COLORS["accent_orange"]),
            ("💳", "Saldo Pendiente",  f"S/ {stats['saldo_pendiente']:.2f}", COLORS["accent_red"]),
            ("📦", "Alertas Stock",    str(stats["alertas_stock"]),    COLORS["yellow"]),
            ("🗓", "Ventas Hoy",       f"S/ {stats['ventas_hoy']:.2f}", COLORS["accent"]),
            ("📈", "Ganancia Est. Hoy", f"S/ {ganancia:.2f}", ganancia_color),
        ]

        for i, (icon, label, value, color) in enumerate(kpis):
            card = tk.Frame(kpi_frame, bg=COLORS["bg_card"], padx=20, pady=18,
                            relief="flat", bd=0)
            card.grid(row=0, column=i, padx=8, pady=4, sticky="ew")
            kpi_frame.columnconfigure(i, weight=1)

            tk.Label(card, text=icon, font=("Segoe UI", 22),
                     bg=COLORS["bg_card"], fg=color).pack()
            tk.Label(card, text=value, font=("Segoe UI", 20, "bold"),
                     bg=COLORS["bg_card"], fg=COLORS["text_primary"]).pack()
            tk.Label(card, text=label, font=("Segoe UI", 9),
                     bg=COLORS["bg_card"], fg=COLORS["text_muted"]).pack()

        # Contenido inferior: accesos rápidos + alertas
        bottom = tk.Frame(self, bg=COLORS["bg_dark"], padx=32, pady=16)
        bottom.pack(fill="both", expand=True)
        bottom.columnconfigure(0, weight=1)
        bottom.columnconfigure(1, weight=1)

        # Accesos rápidos
        left = tk.Frame(bottom, bg=COLORS["bg_card"], padx=24, pady=20)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(left, text="⚡ Accesos Rápidos", font=FONT_H2,
                 bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(anchor="w", pady=(0, 16))

        quick_actions = [
            ("➕  Nuevo Paciente",   "pacientes",  COLORS["accent2"]),
            ("📋  Nueva Receta",     "recetas",    "#1A5276"),
            ("💰  Registrar Venta",  "ventas",     "#1E8449"),
            ("📦  Ver Inventario",   "inventario", "#7D6608"),
        ]
        for label, dest, color in quick_actions:
            btn = tk.Button(left, text=label,
                            font=("Segoe UI", 11),
                            bg=color, fg=COLORS["white"],
                            activebackground=COLORS["accent"],
                            relief="flat", bd=0, pady=10, padx=16,
                            cursor="hand2",
                            command=lambda d=dest: self.app.navigate(d))
            btn.pack(fill="x", pady=4)

        # Panel de alertas stock
        right = tk.Frame(bottom, bg=COLORS["bg_card"], padx=24, pady=20)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        tk.Label(right, text="⚠ Alertas de Stock", font=FONT_H2,
                 bg=COLORS["bg_card"], fg=COLORS["yellow"]).pack(anchor="w", pady=(0, 12))

        if not alerts:
            tk.Label(right, text="✅ Todos los productos tienen\nstock suficiente.",
                     font=FONT_BODY, bg=COLORS["bg_card"], fg=COLORS["accent_green"],
                     justify="left").pack(anchor="w")
        else:
            canvas = tk.Canvas(right, bg=COLORS["bg_card"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(right, orient="vertical", command=canvas.yview)
            canvas.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side="right", fill="y")
            canvas.pack(side="left", fill="both", expand=True)

            inner = tk.Frame(canvas, bg=COLORS["bg_card"])
            canvas.create_window((0, 0), window=inner, anchor="nw")
            inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

            for p in alerts[:15]:
                row = tk.Frame(inner, bg=COLORS["bg_input"], padx=12, pady=8)
                row.pack(fill="x", pady=2)
                color = COLORS["accent_red"] if p["stock"] == 0 else COLORS["accent_orange"]
                tk.Label(row, text=f"{'🔴' if p['stock']==0 else '🟡'} {p['marca']} {p['modelo']}",
                         font=("Segoe UI", 10, "bold"),
                         bg=COLORS["bg_input"], fg=COLORS["text_primary"]).pack(anchor="w")
                tk.Label(row, text=f"Stock: {p['stock']} | Mínimo: {p['stock_minimo']} | {p['categoria']}",
                         font=FONT_SMALL,
                         bg=COLORS["bg_input"], fg=color).pack(anchor="w")
