"""
Módulo de Recetas Oftalmológicas - Vista
"""

import tkinter as tk
from tkinter import ttk, messagebox
from modules.database import (crear_receta, obtener_pacientes,
                               obtener_receta, obtener_recetas_paciente,
                              eliminar_receta, actualizar_receta,validar_fecha,desvincular_receta_ventas)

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

FONT_H1   = ("Segoe UI", 16, "bold")
FONT_H2   = ("Segoe UI", 12, "bold")
FONT_BODY = ("Segoe UI", 11)
FONT_SMALL= ("Segoe UI", 9)

MATERIALES_SUGERIDOS = ["CR-39", "Policarbonato", "Trivex", "Alto Índice 1.60",
              "Alto Índice 1.67", "Alto Índice 1.74", "Vidrio Mineral"]
TIPOS_VISION = ["Lejos", "Cerca", "Bifocal", "Progresivo", "Multifocal"]


class RecetasFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_dark"])
        self.app = app
        self._build()
        self._cargar_recetas()

    def _build(self):
        header = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="📋 Recetas Oftalmológicas", font=FONT_H1,
                 bg=COLORS["bg_dark"], fg=COLORS["accent"]).pack(side="left")
        tk.Button(header, text="➕ Nueva Receta",
                  font=("Segoe UI", 10, "bold"),
                  bg=COLORS["accent2"], fg=COLORS["white"],
                  activebackground=COLORS["accent"],
                  relief="flat", bd=0, padx=14, pady=7, cursor="hand2",
                  command=self._abrir_form_nuevo).pack(side="right")

        # Filtro por paciente
        filter_frame = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=4)
        filter_frame.pack(fill="x")
        tk.Label(filter_frame, text="🔍 Paciente:", font=FONT_BODY,
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self._cargar_recetas())
        ttk.Entry(filter_frame, textvariable=self.search_var, width=36).pack(side="left", padx=8)

        # Footer — se empaqueta ANTES que la tabla para que siempre sea visible
        footer = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=8)
        footer.pack(side="bottom", fill="x")

        self.count_label = tk.Label(footer, text="", font=FONT_SMALL,
                                    bg=COLORS["bg_dark"], fg=COLORS["text_muted"])
        self.count_label.pack(side="left")

        for text, cmd, color in [
            ("👁 Ver Detalle", self._ver_receta, COLORS["accent2"]),
            ("🖨 Imprimir", self._imprimir_receta, "#1A5276"),
            ("✏ Editar", self._editar_receta, "#5D4037"),
            ("🗑 Eliminar", self._eliminar_receta, "#7A1530"),
        ]:
            tk.Button(footer, text=text, font=("Segoe UI", 10),
                      bg=color, fg=COLORS["white"],
                      relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
                      command=cmd).pack(side="right", padx=4)

        # Tabla
        table_frame = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=8)
        table_frame.pack(fill="both", expand=True)

        cols = ("ID", "Paciente", "Fecha",
                "OD Esf", "OD Cil", "OD Eje", "OD DIP",
                "OI Esf", "OI Cil", "OI Eje", "OI DIP",
                "Tipo Visión", "Material", "Precio Lunas", "Médico")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=18)
        widths = [45, 180, 100, 70, 70, 60, 60, 70, 70, 60, 60, 100, 120, 100, 130]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self._ver_receta())



    def _cargar_recetas(self):
        import sqlite3
        from modules.database import get_connection
        conn = get_connection()
        c = conn.cursor()
        busqueda = self.search_var.get()
        query = """
            SELECT r.*, p.nombre as paciente_nombre
            FROM recetas r
            LEFT JOIN pacientes p ON r.paciente_id = p.id
            WHERE 1=1
        """
        params = []
        if busqueda:
            query += " AND p.nombre LIKE ?"
            params.append(f"%{busqueda}%")
        query += " ORDER BY r.fecha DESC, r.id DESC"
        c.execute(query, params)
        rows = [dict(r) for r in c.fetchall()]
        conn.close()

        self.tree.delete(*self.tree.get_children())
        for r in rows:
            precio = r.get("precio_lunas") or 0
            self.tree.insert("", "end", iid=str(r["id"]), values=(
                r["id"], r["paciente_nombre"] or "", r["fecha"],
                r["od_esfera"] or "", r["od_cilindro"] or "",
                r["od_eje"] or "", r["od_dip"] or "",
                r["oi_esfera"] or "", r["oi_cilindro"] or "",
                r["oi_eje"] or "", r["oi_dip"] or "",
                r["tipo_vision"] or "", r["material_luna"] or "",
                f"S/ {precio:.2f}",
                r["medico"] or ""
            ))
        self.count_label.config(text=f"{len(rows)} receta(s)")

    def _abrir_form_nuevo(self):
        RecetaForm(self, None, None, self._cargar_recetas)

    def _editar_receta(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección", "Seleccione una receta.")
            return
        rid = int(sel[0])
        r = obtener_receta(rid)
        if r:
            RecetaEditForm(self, r, self._cargar_recetas)

    def _eliminar_receta(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección", "Seleccione una receta.")
            return
        rid = int(sel[0])
        r = obtener_receta(rid)
        if not r:
            return

        try:
            eliminar_receta(rid)
            self._cargar_recetas()
            messagebox.showinfo("Éxito", "Receta eliminada correctamente.")
        except Exception as e:
            error = str(e)
            if "VENTAS_ASOCIADAS" in error:
                n = error.split(":")[1]
                # Mostrar ventana con opciones
                EliminarRecetaDialog(self, r, rid, n, self._cargar_recetas)
            else:
                messagebox.showerror("Error", error)

    def _imprimir_receta(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección", "Seleccione una receta.")
            return
        rid = int(sel[0])
        r = obtener_receta(rid)
        if r:
            ImprimirRecetaWindow(self, r)

    def _ver_receta(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección", "Seleccione una receta.")
            return
        rid = int(sel[0])
        r = obtener_receta(rid)
        if r:
            RecetaDetalle(self, r)


# ─── Formulario de Receta ─────────────────────────────────────────────────────

class RecetaForm(tk.Toplevel):
    def __init__(self, parent, paciente_id, receta_id, callback):
        super().__init__(parent)
        self.paciente_id = paciente_id
        self.receta_id = receta_id
        self.callback = callback
        self.title("Nueva Receta Oftalmológica")
        self.geometry("680x680")
        self.configure(bg=COLORS["bg_card"])
        self.grab_set()
        self._build()
        if paciente_id:
            self._set_paciente(paciente_id)

    def _num_entry(self, parent, row, col, width=8):
        var = tk.StringVar()
        e = ttk.Entry(parent, textvariable=var, width=width)
        e.grid(row=row, column=col, padx=4, pady=4)
        return var

    def _build(self):
        # Scroll canvas
        canvas = tk.Canvas(self, bg=COLORS["bg_card"], highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=COLORS["bg_card"])
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        tk.Label(inner, text="📋 Nueva Receta Oftalmológica", font=FONT_H1,
                 bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(pady=(18, 8), padx=20, anchor="w")

        # Selección de paciente
        pac_frame = tk.LabelFrame(inner, text=" Paciente ", font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["bg_card"], fg=COLORS["accent"],
                                  labelanchor="nw", padx=16, pady=12)
        pac_frame.pack(fill="x", padx=20, pady=8)

        tk.Label(pac_frame, text="Paciente:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=0, column=0, sticky="w")
        self.pac_var = tk.StringVar()
        pacientes = obtener_pacientes()
        pac_opciones = [f"{p['id']} - {p['nombre']}" for p in pacientes]
        self.pac_combo = ttk.Combobox(pac_frame, textvariable=self.pac_var,
                                      values=pac_opciones, width=36, state="readonly")
        self.pac_combo.grid(row=0, column=1, padx=8)

        tk.Label(pac_frame, text="Médico:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=0, column=2, sticky="w", padx=(16, 0))
        self.medico_var = tk.StringVar()
        ttk.Entry(pac_frame, textvariable=self.medico_var, width=22).grid(row=0, column=3, padx=8)

        tk.Label(pac_frame, text="Fecha:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=1, column=0, sticky="w", pady=6)
        self.fecha_var = tk.StringVar()
        from datetime import datetime
        self.fecha_var.set(datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(pac_frame, textvariable=self.fecha_var, width=14).grid(row=1, column=1, padx=8, sticky="w")

        # Tabla de receta
        tabla_frame = tk.LabelFrame(inner, text=" Graduación ", font=("Segoe UI", 10, "bold"),
                                    bg=COLORS["bg_card"], fg=COLORS["accent"],
                                    labelanchor="nw", padx=16, pady=12)
        tabla_frame.pack(fill="x", padx=20, pady=8)

        headers = ["", "Esfera", "Cilindro", "Eje", "DIP"]
        for col, h in enumerate(headers):
            tk.Label(tabla_frame, text=h, font=("Segoe UI", 10, "bold"),
                     bg=COLORS["bg_card"], fg=COLORS["accent2"]).grid(
                row=0, column=col, padx=4, pady=4)

        tk.Label(tabla_frame, text="Ojo Derecho (OD)", font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_card"], fg=COLORS["text_primary"]).grid(row=1, column=0, sticky="w", padx=4)
        self.od_esfera   = self._num_entry(tabla_frame, 1, 1)
        self.od_cilindro = self._num_entry(tabla_frame, 1, 2)
        self.od_eje      = self._num_entry(tabla_frame, 1, 3)
        self.od_dip      = self._num_entry(tabla_frame, 1, 4)

        tk.Label(tabla_frame, text="Ojo Izquierdo (OI)", font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_card"], fg=COLORS["text_primary"]).grid(row=2, column=0, sticky="w", padx=4)
        self.oi_esfera   = self._num_entry(tabla_frame, 2, 1)
        self.oi_cilindro = self._num_entry(tabla_frame, 2, 2)
        self.oi_eje      = self._num_entry(tabla_frame, 2, 3)
        self.oi_dip      = self._num_entry(tabla_frame, 2, 4)

        # Tipo visión y material
        extra_frame = tk.LabelFrame(inner, text=" Detalles ", font=("Segoe UI", 10, "bold"),
                                    bg=COLORS["bg_card"], fg=COLORS["accent"],
                                    labelanchor="nw", padx=16, pady=12)
        extra_frame.pack(fill="x", padx=20, pady=8)

        tk.Label(extra_frame, text="Tipo de Visión:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=0, column=0, sticky="w")
        self.tipo_var = tk.StringVar()
        ttk.Combobox(extra_frame, textvariable=self.tipo_var,
                     values=TIPOS_VISION, width=18, state="readonly").grid(row=0, column=1, padx=8)

        tk.Label(extra_frame, text="Material de Luna:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=0, column=2, sticky="w", padx=(16, 0))
        self.material_var = tk.StringVar()
        # Campo escribible con sugerencias
        self.material_combo = ttk.Combobox(extra_frame, textvariable=self.material_var,
                                           values=MATERIALES_SUGERIDOS, width=22)  # sin state="readonly"
        self.material_combo.grid(row=0, column=3, padx=8)

        tk.Label(extra_frame, text="Precio Lunas S/:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=2, column=0, sticky="w", pady=6)
        self.precio_lunas_var = tk.StringVar(value="0.00")
        ttk.Entry(extra_frame, textvariable=self.precio_lunas_var, width=12).grid(row=2, column=1, padx=8, sticky="w")

        tk.Label(extra_frame, text="Costo Adquirido S/:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=2, column=2, sticky="w", padx=(16, 0))
        self.costo_lunas_var = tk.StringVar(value="0.00")
        ttk.Entry(extra_frame, textvariable=self.costo_lunas_var, width=12).grid(row=2, column=3, padx=8, sticky="w")

        tk.Label(extra_frame, text="💡 Precio cliente vs costo real",
                 font=("Segoe UI", 8), bg=COLORS["bg_card"],
                 fg=COLORS["text_muted"]).grid(row=3, column=0, columnspan=4, sticky="w", padx=8, pady=(0, 4))

        tk.Label(extra_frame, text="Adición:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=1, column=0, sticky="w", pady=8)
        self.adicion_var = tk.StringVar()
        ttk.Entry(extra_frame, textvariable=self.adicion_var, width=10).grid(row=1, column=1, padx=8, sticky="w")

        # Observaciones
        obs_frame = tk.LabelFrame(inner, text=" Observaciones Médicas ", font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["bg_card"], fg=COLORS["accent"],
                                  labelanchor="nw", padx=16, pady=12)
        obs_frame.pack(fill="x", padx=20, pady=8)
        self.obs_text = tk.Text(obs_frame, height=4,
                                bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                                insertbackground=COLORS["accent"],
                                relief="flat", font=FONT_BODY, padx=6, pady=6)
        self.obs_text.pack(fill="x")

        # Botones
        btn_frame = tk.Frame(inner, bg=COLORS["bg_card"])
        btn_frame.pack(fill="x", padx=20, pady=16)
        tk.Button(btn_frame, text="💾 Guardar Receta",
                  font=("Segoe UI", 11, "bold"),
                  bg=COLORS["accent2"], fg=COLORS["white"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self._guardar).pack(side="right", padx=4)
        tk.Button(btn_frame, text="Cancelar",
                  font=("Segoe UI", 11),
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self.destroy).pack(side="right", padx=4)

    def _set_paciente(self, pid):
        pacientes = obtener_pacientes()
        for i, p in enumerate(pacientes):
            if p["id"] == pid:
                self.pac_combo.current(i)
                break

    def _float_or_none(self, var):
        v = var.get().strip().replace(",", ".")
        try:
            return float(v) if v else None
        except ValueError:
            return None

    def _int_or_none(self, var):
        v = var.get().strip()
        try:
            return int(v) if v else None
        except ValueError:
            return None

    def _guardar(self):
        if not self.pac_var.get():
            messagebox.showerror("Error", "Seleccione un paciente.", parent=self)
            return
        paciente_id = int(self.pac_var.get().split(" - ")[0])

        try:
            precio_lunas = float(self.precio_lunas_var.get().replace(",", ".") or 0)
        except ValueError:
            precio_lunas = 0.0

        try:
            costo_lunas = float(self.costo_lunas_var.get().replace(",", ".") or 0)
        except ValueError:
            costo_lunas = 0.0

        datos = {
            "fecha":       self.fecha_var.get(),
            "od_esfera":   self._float_or_none(self.od_esfera),
            "od_cilindro": self._float_or_none(self.od_cilindro),
            "od_eje":      self._int_or_none(self.od_eje),
            "od_dip":      self._float_or_none(self.od_dip),
            "oi_esfera":   self._float_or_none(self.oi_esfera),
            "oi_cilindro": self._float_or_none(self.oi_cilindro),
            "oi_eje":      self._int_or_none(self.oi_eje),
            "oi_dip":      self._float_or_none(self.oi_dip),
            "tipo_vision": self.tipo_var.get(),
            "material_luna": self.material_var.get(),
            "costo_lunas": costo_lunas,
            "precio_lunas": precio_lunas,
            "adicion":     self._float_or_none(self.adicion_var),
            "observaciones": self.obs_text.get("1.0", "end").strip(),
            "medico":      self.medico_var.get().strip(),
        }

        if not validar_fecha(self.fecha_var.get()):
            messagebox.showerror(
                "Fecha Inválida",
                "El formato de fecha debe ser YYYY-MM-DD.\nEjemplo: 2025-01-30",
                parent=self
            )
            return

        crear_receta(paciente_id, datos)
        messagebox.showinfo("Éxito", "Receta guardada correctamente.", parent=self)
        if self.callback:
            self.callback()
        self.destroy()


# ─── Detalle de Receta ────────────────────────────────────────────────────────

class RecetaDetalle(tk.Toplevel):
    def __init__(self, parent, receta):
        super().__init__(parent)
        self.receta = receta
        self.title(f"Receta #{receta['id']}")
        self.geometry("520x500")
        self.configure(bg=COLORS["bg_card"])
        self.grab_set()
        self._build()

    def _row(self, parent, label, value, row, col_start=0):
        tk.Label(parent, text=label, font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_input"], fg=COLORS["text_secondary"]).grid(
            row=row, column=col_start, sticky="w", padx=12, pady=6)
        tk.Label(parent, text=str(value) if value is not None else "—",
                 font=FONT_BODY, bg=COLORS["bg_input"], fg=COLORS["text_primary"]).grid(
            row=row, column=col_start+1, sticky="w", padx=12, pady=6)

    def _build(self):
        r = self.receta
        tk.Label(self, text=f"📋 Receta #{r['id']} — {r['fecha']}",
                 font=FONT_H1, bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(pady=16, padx=20, anchor="w")

        # Graduación
        grad = tk.LabelFrame(self, text=" Graduación ", font=("Segoe UI", 10, "bold"),
                             bg=COLORS["bg_input"], fg=COLORS["accent"],
                             labelanchor="nw", padx=12, pady=10)
        grad.pack(fill="x", padx=20, pady=6)

        for col_idx, col in enumerate(["", "Esfera", "Cilindro", "Eje", "DIP"]):
            tk.Label(grad, text=col, font=("Segoe UI", 10, "bold"),
                     bg=COLORS["bg_input"], fg=COLORS["accent2"]).grid(
                row=0, column=col_idx, padx=10)

        for row_idx, (label, prefix) in enumerate([("OD", "od"), ("OI", "oi")], 1):
            tk.Label(grad, text=label, font=("Segoe UI", 10, "bold"),
                     bg=COLORS["bg_input"], fg=COLORS["text_primary"]).grid(row=row_idx, column=0, padx=10, pady=4)
            for col_idx, field in enumerate(["esfera", "cilindro", "eje", "dip"], 1):
                val = r.get(f"{prefix}_{field}")
                tk.Label(grad, text=str(val) if val is not None else "—",
                         font=FONT_BODY, bg=COLORS["bg_input"],
                         fg=COLORS["text_primary"]).grid(row=row_idx, column=col_idx, padx=10)

        # Detalles
        det = tk.LabelFrame(self, text=" Detalles ", font=("Segoe UI", 10, "bold"),
                            bg=COLORS["bg_input"], fg=COLORS["accent"],
                            labelanchor="nw", padx=12, pady=10)
        det.pack(fill="x", padx=20, pady=6)
        det.columnconfigure(1, weight=1)
        det.columnconfigure(3, weight=1)

        # Fila 0
        tk.Label(det, text="Tipo Visión:", font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_input"], fg=COLORS["text_secondary"]).grid(
            row=0, column=0, sticky="w", padx=12, pady=6)
        tk.Label(det, text=r.get("tipo_vision") or "—", font=FONT_BODY,
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"]).grid(
            row=0, column=1, sticky="w", padx=12, pady=6)

        tk.Label(det, text="Material:", font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_input"], fg=COLORS["text_secondary"]).grid(
            row=0, column=2, sticky="w", padx=12, pady=6)
        tk.Label(det, text=r.get("material_luna") or "—", font=FONT_BODY,
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"]).grid(
            row=0, column=3, sticky="w", padx=12, pady=6)

        # Fila 1
        tk.Label(det, text="Precio Lunas:", font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_input"], fg=COLORS["text_secondary"]).grid(
            row=1, column=0, sticky="w", padx=12, pady=6)
        tk.Label(det, text=f"S/ {r.get('precio_lunas') or 0:.2f}", font=FONT_BODY,
                 bg=COLORS["bg_input"], fg=COLORS["accent_green"]).grid(
            row=1, column=1, sticky="w", padx=12, pady=6)

        tk.Label(det, text="Costo Adquirido:", font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_input"], fg=COLORS["text_secondary"]).grid(
            row=1, column=2, sticky="w", padx=12, pady=6)
        tk.Label(det, text=f"S/ {r.get('costo_lunas') or 0:.2f}", font=FONT_BODY,
                 bg=COLORS["bg_input"], fg=COLORS["accent_red"]).grid(
            row=1, column=3, sticky="w", padx=12, pady=6)

        # Fila 2
        tk.Label(det, text="Adición:", font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_input"], fg=COLORS["text_secondary"]).grid(
            row=2, column=0, sticky="w", padx=12, pady=6)
        tk.Label(det, text=str(r.get("adicion") or "—"), font=FONT_BODY,
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"]).grid(
            row=2, column=1, sticky="w", padx=12, pady=6)

        tk.Label(det, text="Médico:", font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_input"], fg=COLORS["text_secondary"]).grid(
            row=2, column=2, sticky="w", padx=12, pady=6)
        tk.Label(det, text=r.get("medico") or "—", font=FONT_BODY,
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"]).grid(
            row=2, column=3, sticky="w", padx=12, pady=6)

        # Obs
        if r.get("observaciones"):
            obs_frame = tk.LabelFrame(self, text=" Observaciones ", font=("Segoe UI", 10, "bold"),
                                      bg=COLORS["bg_input"], fg=COLORS["accent"],
                                      labelanchor="nw", padx=12, pady=8)
            obs_frame.pack(fill="x", padx=20, pady=6)
            tk.Label(obs_frame, text=r["observaciones"], font=FONT_BODY,
                     bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                     wraplength=430, justify="left").pack(anchor="w")

        tk.Button(self, text="Cerrar", font=FONT_BODY,
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self.destroy).pack(pady=16)
# ─── Ventana de Impresión de Receta ──────────────────────────────────────────

class ImprimirRecetaWindow(tk.Toplevel):
    def __init__(self, parent, receta):
        super().__init__(parent)
        self.receta = receta
        self.title(f"Imprimir Receta #{receta['id']}")
        self.geometry("520x600")
        self.configure(bg=COLORS["white"])
        self.grab_set()
        self._build()

    def _build(self):
        from modules.database import obtener_paciente
        r = self.receta
        pac = obtener_paciente(r["paciente_id"])
        pac_nombre = pac["nombre"] if pac else "—"
        pac_telefono = pac["telefono"] if pac else "—"

        # Botones arriba
        btn_frame = tk.Frame(self, bg=COLORS["bg_card"], pady=8)
        btn_frame.pack(fill="x")
        tk.Button(btn_frame, text="🖨 Imprimir",
                  font=("Segoe UI", 11, "bold"),
                  bg="#1A5276", fg=COLORS["white"],
                  relief="flat", bd=0, padx=20, pady=7, cursor="hand2",
                  command=self._imprimir).pack(side="left", padx=12)
        tk.Button(btn_frame, text="Cerrar",
                  font=("Segoe UI", 11),
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=20, pady=7, cursor="hand2",
                  command=self.destroy).pack(side="left", padx=4)

        # Vista previa de la receta (frame blanco tipo hoja)
        hoja = tk.Frame(self, bg=COLORS["white"],
                        highlightbackground="#CCCCCC",
                        highlightthickness=1,
                        padx=30, pady=20)
        hoja.pack(fill="both", expand=True, padx=16, pady=12)

        # Encabezado
        tk.Label(hoja, text="ÓPTICA PLUS ", font=("Segoe UI", 18, "bold"),
                 bg=COLORS["white"], fg="#0076A8").pack()
        tk.Label(hoja, text="Receta Oftalmológica",
                 font=("Segoe UI", 11), bg=COLORS["white"],
                 fg="#555555").pack()

        tk.Frame(hoja, bg="#0076A8", height=2).pack(fill="x", pady=10)

        # Datos del paciente
        info = tk.Frame(hoja, bg=COLORS["white"])
        info.pack(fill="x", pady=4)
        info.columnconfigure(1, weight=1)
        info.columnconfigure(3, weight=1)

        def lbl_info(parent, text, val, row, col):
            tk.Label(parent, text=text, font=("Segoe UI", 10, "bold"),
                     bg=COLORS["white"], fg="#333333").grid(
                row=row, column=col, sticky="w", pady=2)
            tk.Label(parent, text=val, font=("Segoe UI", 10),
                     bg=COLORS["white"], fg="#000000").grid(
                row=row, column=col+1, sticky="w", padx=(4, 20), pady=2)

        lbl_info(info, "Paciente:", pac_nombre, 0, 0)
        lbl_info(info, "Teléfono:", pac_telefono, 0, 2)
        lbl_info(info, "Fecha:", r.get("fecha") or "—", 1, 0)
        lbl_info(info, "Médico:", r.get("medico") or "—", 1, 2)

        tk.Frame(hoja, bg="#DDDDDD", height=1).pack(fill="x", pady=8)

        # Tabla de graduación
        tabla = tk.Frame(hoja, bg=COLORS["white"])
        tabla.pack(fill="x")

        headers = ["", "Esfera", "Cilindro", "Eje", "DIP"]
        col_widths = [14, 10, 10, 8, 8]
        for col, (h, w) in enumerate(zip(headers, col_widths)):
            tk.Label(tabla, text=h, font=("Segoe UI", 10, "bold"),
                     bg="#E8F4FD", fg="#0076A8",
                     width=w, relief="solid", bd=1,
                     padx=4, pady=6).grid(row=0, column=col, sticky="ew")

        for row_idx, (label, prefix) in enumerate([("Ojo Derecho (OD)", "od"),
                                                    ("Ojo Izquierdo (OI)", "oi")], 1):
            tk.Label(tabla, text=label, font=("Segoe UI", 10, "bold"),
                     bg="#F8F8F8", fg="#333333",
                     width=14, relief="solid", bd=1,
                     padx=4, pady=6).grid(row=row_idx, column=0, sticky="ew")
            for col_idx, field in enumerate(["esfera", "cilindro", "eje", "dip"], 1):
                val = r.get(f"{prefix}_{field}")
                w = col_widths[col_idx]
                tk.Label(tabla, text=str(val) if val is not None else "—",
                         font=("Segoe UI", 10),
                         bg=COLORS["white"], fg="#000000",
                         width=w, relief="solid", bd=1,
                         padx=4, pady=6).grid(row=row_idx, column=col_idx, sticky="ew")

        tk.Frame(hoja, bg="#DDDDDD", height=1).pack(fill="x", pady=10)

        # Detalles
        det = tk.Frame(hoja, bg=COLORS["white"])
        det.pack(fill="x")
        det.columnconfigure(1, weight=1)
        det.columnconfigure(3, weight=1)

        def lbl_det(parent, text, val, row, col, color="#000000"):
            tk.Label(parent, text=text, font=("Segoe UI", 10, "bold"),
                     bg=COLORS["white"], fg="#333333").grid(
                row=row, column=col, sticky="w", pady=3)
            tk.Label(parent, text=val, font=("Segoe UI", 10),
                     bg=COLORS["white"], fg=color).grid(
                row=row, column=col+1, sticky="w", padx=(4, 20), pady=3)

        lbl_det(det, "Tipo Visión:", r.get("tipo_vision") or "—", 0, 0)
        lbl_det(det, "Material:", r.get("material_luna") or "—", 0, 2)
        lbl_det(det, "Adición:", str(r.get("adicion") or "—"), 1, 0)
        #lbl_det(det, "Precio Lunas:",
            #    f"S/ {r.get('precio_lunas') or 0:.2f}", 1, 2, "#1E8449")

        # Observaciones
        if r.get("observaciones"):
            tk.Frame(hoja, bg="#DDDDDD", height=1).pack(fill="x", pady=8)
            tk.Label(hoja, text="Observaciones:", font=("Segoe UI", 10, "bold"),
                     bg=COLORS["white"], fg="#333333").pack(anchor="w")
            tk.Label(hoja, text=r["observaciones"],
                     font=("Segoe UI", 10),
                     bg=COLORS["white"], fg="#000000",
                     wraplength=440, justify="left").pack(anchor="w", pady=4)

        tk.Frame(hoja, bg="#0076A8", height=2).pack(fill="x", pady=12)
        tk.Label(hoja, text="Gracias por su preferencia",
                 font=("Segoe UI", 9, "italic"),
                 bg=COLORS["white"], fg="#888888").pack()

    def _imprimir(self):
        import tempfile, os, subprocess, sys
        from datetime import datetime

        r = self.receta
        from modules.database import obtener_paciente
        pac = obtener_paciente(r["paciente_id"])
        pac_nombre = pac["nombre"] if pac else "—"
        pac_tel = pac["telefono"] if pac else "—"

        def val(v):
            return str(v) if v is not None else "—"

        html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 40px; color: #222; }}
  h1 {{ color: #0076A8; margin-bottom: 2px; }}
  h2 {{ color: #555; font-weight: normal; margin-top: 0; font-size: 14px; }}
  .linea {{ border-top: 2px solid #0076A8; margin: 12px 0; }}
  .linea-gris {{ border-top: 1px solid #CCC; margin: 10px 0; }}
  .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px 20px; margin: 8px 0; }}
  .label {{ font-weight: bold; color: #444; font-size: 13px; }}
  .val {{ font-size: 13px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
  th {{ background: #E8F4FD; color: #0076A8; padding: 8px; border: 1px solid #CCC; font-size: 13px; }}
  td {{ padding: 8px; border: 1px solid #CCC; text-align: center; font-size: 13px; }}
  td:first-child {{ text-align: left; font-weight: bold; background: #F8F8F8; }}
  .precio {{ color: #1E8449; font-weight: bold; }}
  .footer {{ text-align: center; color: #999; font-style: italic; margin-top: 20px; font-size: 12px; }}
  @media print {{ body {{ margin: 20px; }} }}
</style>
</head><body>
<h1>ÓPTICA PLUS</h1>
<h2>Receta Oftalmológica — #{r['id']}</h2>
<div class="linea"></div>
<div class="grid2">
  <div><span class="label">Paciente:</span> <span class="val">{pac_nombre}</span></div>
  <div><span class="label">Teléfono:</span> <span class="val">{pac_tel}</span></div>
  <div><span class="label">Fecha:</span> <span class="val">{r.get('fecha') or '—'}</span></div>
  <div><span class="label">Médico:</span> <span class="val">{r.get('medico') or '—'}</span></div>
</div>
<div class="linea-gris"></div>
<table>
  <tr>
    <th></th><th>Esfera</th><th>Cilindro</th><th>Eje</th><th>DIP</th>
  </tr>
  <tr>
    <td>Ojo Derecho (OD)</td>
    <td>{val(r.get('od_esfera'))}</td>
    <td>{val(r.get('od_cilindro'))}</td>
    <td>{val(r.get('od_eje'))}</td>
    <td>{val(r.get('od_dip'))}</td>
  </tr>
  <tr>
    <td>Ojo Izquierdo (OI)</td>
    <td>{val(r.get('oi_esfera'))}</td>
    <td>{val(r.get('oi_cilindro'))}</td>
    <td>{val(r.get('oi_eje'))}</td>
    <td>{val(r.get('oi_dip'))}</td>
  </tr>
</table>
<div class="linea-gris"></div>
<div class="grid2">
  <div><span class="label">Tipo Visión:</span> <span class="val">{r.get('tipo_vision') or '—'}</span>></div>
  <div><span class="label">Material:</span> <span class="val">{r.get('material_luna') or '—'}</span></div>
  <div><span class="label">Adición:</span> <span class="val">{val(r.get('adicion'))}</span></div>  

</div>
{"<div class='linea-gris'></div><p><span class='label'>Observaciones:</span> " + r['observaciones'] + "</p>" if r.get('observaciones') else ""}
<div class="linea"></div>
<p class="footer">Gracias por su preferencia — Óptica Pro</p>
</body></html>"""

        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".html",
                                          mode="w", encoding="utf-8")
        tmp.write(html)
        tmp.close()

        if sys.platform == "win32":
            os.startfile(tmp.name)
        elif sys.platform == "darwin":
            subprocess.run(["open", tmp.name])
        else:
            subprocess.run(["xdg-open", tmp.name])

        messagebox.showinfo(
            "Imprimir",
            "Se abrió la receta en tu navegador.\n\nPresiona Ctrl+P para imprimir.",
            parent=self
        )
# ─── Formulario de Edición de Receta ─────────────────────────────────────────


class RecetaEditForm(tk.Toplevel):
    def __init__(self, parent, receta, callback):
        super().__init__(parent)
        self.receta = receta
        self.callback = callback
        self.title(f"Editar Receta #{receta['id']}")
        self.geometry("680x700")
        self.configure(bg=COLORS["bg_card"])
        self.grab_set()
        self._build()
        self._cargar_datos()

    def _num_entry(self, parent, row, col, width=8):
        var = tk.StringVar()
        e = ttk.Entry(parent, textvariable=var, width=width)
        e.grid(row=row, column=col, padx=4, pady=4)
        return var

    def _build(self):
        canvas = tk.Canvas(self, bg=COLORS["bg_card"], highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=COLORS["bg_card"])
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")))

        tk.Label(inner, text=f"✏ Editar Receta #{self.receta['id']}",
                 font=FONT_H1, bg=COLORS["bg_card"],
                 fg=COLORS["accent"]).pack(pady=(18, 8), padx=20, anchor="w")

        # Fecha y médico
        pac_frame = tk.LabelFrame(inner, text=" Datos Generales ",
                                  font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["bg_card"], fg=COLORS["accent"],
                                  labelanchor="nw", padx=16, pady=12)
        pac_frame.pack(fill="x", padx=20, pady=8)

        tk.Label(pac_frame, text="Fecha:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=0, column=0, sticky="w")
        self.fecha_var = tk.StringVar()
        ttk.Entry(pac_frame, textvariable=self.fecha_var, width=14).grid(
            row=0, column=1, padx=8)

        tk.Label(pac_frame, text="Médico:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=0, column=2, sticky="w", padx=(16, 0))
        self.medico_var = tk.StringVar()
        ttk.Entry(pac_frame, textvariable=self.medico_var, width=22).grid(
            row=0, column=3, padx=8)

        # Graduación
        tabla_frame = tk.LabelFrame(inner, text=" Graduación ",
                                    font=("Segoe UI", 10, "bold"),
                                    bg=COLORS["bg_card"], fg=COLORS["accent"],
                                    labelanchor="nw", padx=16, pady=12)
        tabla_frame.pack(fill="x", padx=20, pady=8)

        for col, h in enumerate(["", "Esfera", "Cilindro", "Eje", "DIP"]):
            tk.Label(tabla_frame, text=h, font=("Segoe UI", 10, "bold"),
                     bg=COLORS["bg_card"], fg=COLORS["accent2"]).grid(
                row=0, column=col, padx=4, pady=4)

        tk.Label(tabla_frame, text="Ojo Derecho (OD)",
                 font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_card"], fg=COLORS["text_primary"]).grid(
            row=1, column=0, sticky="w", padx=4)
        self.od_esfera = self._num_entry(tabla_frame, 1, 1)
        self.od_cilindro = self._num_entry(tabla_frame, 1, 2)
        self.od_eje = self._num_entry(tabla_frame, 1, 3)
        self.od_dip = self._num_entry(tabla_frame, 1, 4)

        tk.Label(tabla_frame, text="Ojo Izquierdo (OI)",
                 font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_card"], fg=COLORS["text_primary"]).grid(
            row=2, column=0, sticky="w", padx=4)
        self.oi_esfera = self._num_entry(tabla_frame, 2, 1)
        self.oi_cilindro = self._num_entry(tabla_frame, 2, 2)
        self.oi_eje = self._num_entry(tabla_frame, 2, 3)
        self.oi_dip = self._num_entry(tabla_frame, 2, 4)

        # Detalles
        extra_frame = tk.LabelFrame(inner, text=" Detalles ",
                                    font=("Segoe UI", 10, "bold"),
                                    bg=COLORS["bg_card"], fg=COLORS["accent"],
                                    labelanchor="nw", padx=16, pady=12)
        extra_frame.pack(fill="x", padx=20, pady=8)

        tk.Label(extra_frame, text="Tipo de Visión:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=0, column=0, sticky="w")
        self.tipo_var = tk.StringVar()
        ttk.Combobox(extra_frame, textvariable=self.tipo_var,
                     values=TIPOS_VISION, width=18, state="readonly").grid(
            row=0, column=1, padx=8)

        tk.Label(extra_frame, text="Material de Luna:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=0, column=2, sticky="w", padx=(16, 0))
        self.material_var = tk.StringVar()
        ttk.Combobox(extra_frame, textvariable=self.material_var,
                     values=MATERIALES_SUGERIDOS, width=22).grid(
            row=0, column=3, padx=8)

        tk.Label(extra_frame, text="Precio Lunas S/:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=1, column=0, sticky="w", pady=8)
        self.precio_lunas_var = tk.StringVar(value="0.00")
        ttk.Entry(extra_frame, textvariable=self.precio_lunas_var,
                  width=12).grid(row=1, column=1, padx=8, sticky="w")

        tk.Label(extra_frame, text="Costo Adquirido S/:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=1, column=2, sticky="w", padx=(16, 0))
        self.costo_lunas_var = tk.StringVar(value="0.00")
        ttk.Entry(extra_frame, textvariable=self.costo_lunas_var,
                  width=12).grid(row=1, column=3, padx=8, sticky="w")

        tk.Label(extra_frame, text="Adición:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=2, column=0, sticky="w", pady=6)
        self.adicion_var = tk.StringVar()
        ttk.Entry(extra_frame, textvariable=self.adicion_var,
                  width=10).grid(row=2, column=1, padx=8, sticky="w")

        # Observaciones
        obs_frame = tk.LabelFrame(inner, text=" Observaciones Médicas ",
                                  font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["bg_card"], fg=COLORS["accent"],
                                  labelanchor="nw", padx=16, pady=12)
        obs_frame.pack(fill="x", padx=20, pady=8)
        self.obs_text = tk.Text(obs_frame, height=4,
                                bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                                insertbackground=COLORS["accent"],
                                relief="flat", font=FONT_BODY, padx=6, pady=6)
        self.obs_text.pack(fill="x")

        # Botones
        btn_frame = tk.Frame(inner, bg=COLORS["bg_card"])
        btn_frame.pack(fill="x", padx=20, pady=16)
        tk.Button(btn_frame, text="💾 Guardar Cambios",
                  font=("Segoe UI", 11, "bold"),
                  bg=COLORS["accent2"], fg=COLORS["white"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self._guardar).pack(side="right", padx=4)
        tk.Button(btn_frame, text="Cancelar",
                  font=("Segoe UI", 11),
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self.destroy).pack(side="right", padx=4)

    def _cargar_datos(self):
        r = self.receta
        self.fecha_var.set(r.get("fecha") or "")
        self.medico_var.set(r.get("medico") or "")
        self.od_esfera.set(str(r.get("od_esfera") or ""))
        self.od_cilindro.set(str(r.get("od_cilindro") or ""))
        self.od_eje.set(str(r.get("od_eje") or ""))
        self.od_dip.set(str(r.get("od_dip") or ""))
        self.oi_esfera.set(str(r.get("oi_esfera") or ""))
        self.oi_cilindro.set(str(r.get("oi_cilindro") or ""))
        self.oi_eje.set(str(r.get("oi_eje") or ""))
        self.oi_dip.set(str(r.get("oi_dip") or ""))
        self.tipo_var.set(r.get("tipo_vision") or "")
        self.material_var.set(r.get("material_luna") or "")
        self.precio_lunas_var.set(str(r.get("precio_lunas") or "0.00"))
        self.costo_lunas_var.set(str(r.get("costo_lunas") or "0.00"))
        self.adicion_var.set(str(r.get("adicion") or ""))
        if r.get("observaciones"):
            self.obs_text.insert("1.0", r["observaciones"])

    def _float_or_none(self, var):
        v = var.get().strip().replace(",", ".")
        try:
            return float(v) if v else None
        except ValueError:
            return None

    def _int_or_none(self, var):
        v = var.get().strip()
        try:
            return int(v) if v else None
        except ValueError:
            return None

    def _guardar(self):
        try:
            precio_lunas = float(
                self.precio_lunas_var.get().replace(",", ".") or 0)
        except ValueError:
            precio_lunas = 0.0
        try:
            costo_lunas = float(
                self.costo_lunas_var.get().replace(",", ".") or 0)
        except ValueError:
            costo_lunas = 0.0

        datos = {
            "fecha": self.fecha_var.get(),
            "od_esfera": self._float_or_none(self.od_esfera),
            "od_cilindro": self._float_or_none(self.od_cilindro),
            "od_eje": self._int_or_none(self.od_eje),
            "od_dip": self._float_or_none(self.od_dip),
            "oi_esfera": self._float_or_none(self.oi_esfera),
            "oi_cilindro": self._float_or_none(self.oi_cilindro),
            "oi_eje": self._int_or_none(self.oi_eje),
            "oi_dip": self._float_or_none(self.oi_dip),
            "tipo_vision": self.tipo_var.get(),
            "material_luna": self.material_var.get(),
            "precio_lunas": precio_lunas,
            "costo_lunas": costo_lunas,
            "adicion": self._float_or_none(self.adicion_var),
            "observaciones": self.obs_text.get("1.0", "end").strip(),
            "medico": self.medico_var.get().strip(),
        }
        actualizar_receta(self.receta["id"], datos)
        messagebox.showinfo("Éxito", "Receta actualizada correctamente.",
                            parent=self)
        self.callback()
        self.destroy()

# ─── Diálogo Eliminar Receta con Ventas Asociadas ────────────────────────────

class EliminarRecetaDialog(tk.Toplevel):
    def __init__(self, parent, receta, rid, n_ventas, callback):
        super().__init__(parent)
        self.rid = rid
        self.callback = callback
        self.title("Receta con Ventas Asociadas")
        self.geometry("460x320")
        self.configure(bg=COLORS["bg_card"])
        self.resizable(False, False)
        self.grab_set()
        self._build(receta, n_ventas)

    def _build(self, r, n_ventas):
        # Ícono y título
        tk.Label(self, text="⚠", font=("Segoe UI", 32),
                 bg=COLORS["bg_card"], fg=COLORS["yellow"]).pack(pady=(20, 4))

        tk.Label(self, text="Receta con Ventas Asociadas",
                 font=("Segoe UI", 14, "bold"),
                 bg=COLORS["bg_card"], fg=COLORS["text_primary"]).pack()

        # Información
        info_frame = tk.Frame(self, bg=COLORS["bg_input"],
                              padx=20, pady=12)
        info_frame.pack(fill="x", padx=20, pady=12)

        tk.Label(info_frame,
                 text=f"La receta #{r['id']} del {r['fecha']} tiene\n"
                      f"{n_ventas} venta(s) vinculada(s).",
                 font=FONT_BODY, bg=COLORS["bg_input"],
                 fg=COLORS["text_primary"],
                 justify="center").pack()

        # Opciones
        tk.Label(self, text="¿Qué desea hacer?",
                 font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_card"],
                 fg=COLORS["text_secondary"]).pack(pady=(4, 8))

        btn_frame = tk.Frame(self, bg=COLORS["bg_card"])
        btn_frame.pack(fill="x", padx=20, pady=4)

        # Opción 1 — Desvincular y eliminar
        tk.Button(btn_frame,
                  text="🔗 Desvincular de ventas y eliminar receta",
                  font=("Segoe UI", 10),
                  bg="#7D6608", fg=COLORS["white"],
                  relief="flat", bd=0, padx=12, pady=8,
                  cursor="hand2", anchor="w",
                  command=self._desvincular_y_eliminar).pack(fill="x", pady=3)

        tk.Label(btn_frame,
                 text="  Las ventas quedan sin receta vinculada pero no se eliminan.",
                 font=("Segoe UI", 8),
                 bg=COLORS["bg_card"],
                 fg=COLORS["text_muted"]).pack(anchor="w", pady=(0, 6))

        # Opción 2 — Cancelar
        tk.Button(btn_frame,
                  text="✖ Cancelar — no eliminar la receta",
                  font=("Segoe UI", 10),
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=12, pady=8,
                  cursor="hand2", anchor="w",
                  command=self.destroy).pack(fill="x", pady=3)

        tk.Label(btn_frame,
                 text="  La receta se mantiene tal como está.",
                 font=("Segoe UI", 8),
                 bg=COLORS["bg_card"],
                 fg=COLORS["text_muted"]).pack(anchor="w")

    def _desvincular_y_eliminar(self):
        if messagebox.askyesno(
            "Confirmar",
            "¿Está seguro?\n\n"
            "Las ventas asociadas quedarán sin receta vinculada.\n"
            "Esta acción no se puede deshacer.",
            parent=self
        ):
            try:
                desvincular_receta_ventas(self.rid)
                self.callback()
                messagebox.showinfo(
                    "Éxito",
                    "Receta eliminada y ventas desvinculadas correctamente.",
                    parent=self
                )
                self.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=self)
