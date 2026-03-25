"""
Módulo de Pacientes - Vista
"""

import tkinter as tk
from tkinter import ttk, messagebox
from modules.database import (crear_paciente, obtener_pacientes,
                               obtener_paciente, actualizar_paciente,
                               eliminar_paciente, obtener_recetas_paciente)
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


FONT_H1 = ("Segoe UI", 16, "bold")
FONT_H2 = ("Segoe UI", 12, "bold")
FONT_BODY = ("Segoe UI", 11)
FONT_SMALL = ("Segoe UI", 9)


class PacientesFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_dark"])
        self.app = app
        self._build()
        self._cargar_pacientes()

    def _build(self):
        # Header
        header = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="👥 Pacientes", font=FONT_H1,
                 bg=COLORS["bg_dark"], fg=COLORS["accent"]).pack(side="left")

        # Botón nuevo
        tk.Button(header, text="➕ Nuevo Paciente",
                  font=("Segoe UI", 10, "bold"),
                  bg=COLORS["accent2"], fg=COLORS["white"],
                  activebackground=COLORS["accent"],
                  relief="flat", bd=0, padx=14, pady=7, cursor="hand2",
                  command=self._abrir_form_nuevo).pack(side="right")

        # Buscador
        search_frame = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=4)
        search_frame.pack(fill="x")
        tk.Label(search_frame, text="🔍", font=("Segoe UI", 13),
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left", padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self._cargar_pacientes())
        entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        entry.pack(side="left")
        tk.Label(search_frame, text="Buscar por nombre o teléfono",
                 font=FONT_SMALL, bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left", padx=8)

        # Tabla
        table_frame = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=8)
        table_frame.pack(fill="both", expand=True)

        cols = ("ID", "Nombre", "Edad", "Teléfono", "Fecha Registro", "Observaciones")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=20)

        widths = [50, 220, 60, 130, 120, 240]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center" if w < 150 else "w")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self._abrir_detalle)

        # Pie de tabla
        footer = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=8)
        footer.pack(fill="x")
        self.count_label = tk.Label(footer, text="", font=FONT_SMALL,
                                    bg=COLORS["bg_dark"], fg=COLORS["text_muted"])
        self.count_label.pack(side="left")

        # Botones de acción
        for text, cmd, color in [
            ("✏ Editar",   self._editar_seleccionado,   COLORS["accent2"]),
            ("🗑 Eliminar", self._eliminar_seleccionado, "#7A1530"),
            ("📋 Recetas",  self._ver_recetas,           "#1A5276"),
        ]:
            tk.Button(footer, text=text, font=("Segoe UI", 10),
                      bg=color, fg=COLORS["white"],
                      relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
                      command=cmd).pack(side="right", padx=4)

    def _cargar_pacientes(self):
        self.tree.delete(*self.tree.get_children())
        pacientes = obtener_pacientes(self.search_var.get())
        for p in pacientes:
            self.tree.insert("", "end", iid=str(p["id"]), values=(
                p["id"], p["nombre"], p["edad"] or "",
                p["telefono"] or "", p["fecha_registro"] or "",
                p["observaciones"] or ""
            ))
        self.count_label.config(text=f"{len(pacientes)} paciente(s) encontrado(s)")

    def _get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección", "Seleccione un paciente de la lista.")
            return None
        return int(sel[0])

    def _abrir_form_nuevo(self):
        PacienteForm(self, None, self._cargar_pacientes)

    def _abrir_detalle(self, event):
        pid = self._get_selected_id()
        if pid:
            PacienteForm(self, pid, self._cargar_pacientes)

    def _editar_seleccionado(self):
        pid = self._get_selected_id()
        if pid:
            PacienteForm(self, pid, self._cargar_pacientes)

    def _eliminar_seleccionado(self):
        pid = self._get_selected_id()
        if not pid:
            return
        pac = obtener_paciente(pid)
        if messagebox.askyesno("Confirmar",
                               f"¿Eliminar al paciente '{pac['nombre']}'?\n\nEsta acción no se puede deshacer."):
            try:
                eliminar_paciente(pid)
                self._cargar_pacientes()
                messagebox.showinfo("Éxito", "Paciente eliminado correctamente.")
            except Exception as e:
                messagebox.showerror("Error", f"No se puede eliminar: {e}")

    def _ver_recetas(self):
        pid = self._get_selected_id()
        if pid:
            pac = obtener_paciente(pid)
            HistorialRecetasWindow(self, pac)


# ─── Formulario de Paciente ───────────────────────────────────────────────────

class PacienteForm(tk.Toplevel):
    def __init__(self, parent, paciente_id, callback):
        super().__init__(parent)
        self.paciente_id = paciente_id
        self.callback = callback
        self.title("Nuevo Paciente" if not paciente_id else "Editar Paciente")
        self.geometry("480x420")
        self.configure(bg=COLORS["bg_card"])
        self.resizable(False, False)
        self.grab_set()
        self._build()
        if paciente_id:
            self._cargar_datos()

    def _field(self, parent, label, row, var, **kwargs):
        tk.Label(parent, text=label, font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=row, column=0, sticky="w", padx=16, pady=6)
        entry = ttk.Entry(parent, textvariable=var, width=32, **kwargs)
        entry.grid(row=row, column=1, sticky="ew", padx=16, pady=6)
        return entry

    def _build(self):
        tk.Label(self, text="👤 Datos del Paciente", font=FONT_H1,
                 bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(pady=(18, 6))

        form = tk.Frame(self, bg=COLORS["bg_card"])
        form.pack(fill="both", expand=True, padx=16)
        form.columnconfigure(1, weight=1)

        self.v_nombre   = tk.StringVar()
        self.v_edad     = tk.StringVar()
        self.v_telefono = tk.StringVar()
        self.v_direccion = tk.StringVar()
        self.v_obs      = tk.StringVar()

        self._field(form, "Nombre *",    0, self.v_nombre)
        self._field(form, "Edad",        1, self.v_edad)
        self._field(form, "Teléfono",    2, self.v_telefono)
        self._field(form, "Dirección",   3, self.v_direccion)

        tk.Label(form, text="Observaciones", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=4, column=0, sticky="nw", padx=16, pady=6)
        self.obs_text = tk.Text(form, height=3, width=32,
                                bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                                insertbackground=COLORS["accent"],
                                relief="flat", font=FONT_BODY, padx=6, pady=6)
        self.obs_text.grid(row=4, column=1, sticky="ew", padx=16, pady=6)

        # Botones
        btn_frame = tk.Frame(self, bg=COLORS["bg_card"])
        btn_frame.pack(fill="x", padx=16, pady=16)

        tk.Button(btn_frame, text="💾 Guardar",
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
        p = obtener_paciente(self.paciente_id)
        if p:
            self.v_nombre.set(p["nombre"] or "")
            self.v_edad.set(str(p["edad"] or ""))
            self.v_telefono.set(p["telefono"] or "")
            self.v_direccion.set(p["direccion"] or "")
            self.obs_text.insert("1.0", p["observaciones"] or "")

    def _guardar(self):
        nombre = self.v_nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "El nombre es obligatorio.", parent=self)
            return
        try:
            edad = int(self.v_edad.get()) if self.v_edad.get().strip() else None
        except ValueError:
            messagebox.showerror("Error", "La edad debe ser un número.", parent=self)
            return

        obs = self.obs_text.get("1.0", "end").strip()
        if self.paciente_id:
            actualizar_paciente(self.paciente_id, nombre, edad,
                                self.v_telefono.get(), self.v_direccion.get(), obs)
        else:
            crear_paciente(nombre, edad, self.v_telefono.get(),
                           self.v_direccion.get(), obs)
        self.callback()
        self.destroy()


# ─── Historial de Recetas ─────────────────────────────────────────────────────

class HistorialRecetasWindow(tk.Toplevel):
    def __init__(self, parent, paciente):
        super().__init__(parent)
        self.paciente = paciente
        self.title(f"Historial de Recetas — {paciente['nombre']}")
        self.geometry("700x480")
        self.configure(bg=COLORS["bg_card"])
        self.grab_set()
        self._build()

    def _build(self):
        tk.Label(self, text=f"📋 Historial de Recetas: {self.paciente['nombre']}",
                 font=FONT_H1, bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(pady=16, padx=20, anchor="w")

        cols = ("Fecha", "OD Esf", "OD Cil", "OD Eje", "OI Esf", "OI Cil", "OI Eje",
                "Tipo Visión", "Material", "Observaciones")
        tree = ttk.Treeview(self, columns=cols, show="headings", height=12)
        widths = [100, 70, 70, 60, 70, 70, 60, 100, 100, 180]
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w)
        vsb = ttk.Scrollbar(self, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y", padx=(0, 12))
        tree.pack(fill="both", expand=True, padx=20, pady=8)

        recetas = obtener_recetas_paciente(self.paciente["id"])
        if not recetas:
            tk.Label(self, text="No hay recetas registradas para este paciente.",
                     font=FONT_BODY, bg=COLORS["bg_card"], fg=COLORS["text_muted"]).pack(pady=20)
        for r in recetas:
            tree.insert("", "end", values=(
                r["fecha"], r["od_esfera"], r["od_cilindro"], r["od_eje"],
                r["oi_esfera"], r["oi_cilindro"], r["oi_eje"],
                r["tipo_vision"], r["material_luna"], r["observaciones"]
            ))

        tk.Button(self, text="Cerrar", font=FONT_BODY,
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self.destroy).pack(pady=12)
