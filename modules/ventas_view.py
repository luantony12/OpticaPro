"""
Módulo de Ventas y Administración - Vista
"""

import tkinter as tk
from tkinter import ttk, messagebox
from modules.database import (crear_venta, obtener_ventas, obtener_venta,
                               actualizar_estado_entrega, actualizar_venta,
                               registrar_abono, obtener_abonos, obtener_pacientes,
                               obtener_recetas_paciente, obtener_productos,validar_fecha,
                               CATEGORIAS)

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

ESTADOS_ENTREGA = ["Pendiente", "En proceso", "Entregado","Cancelado"]


class VentasFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_dark"])
        self.app = app
        self._build()
        self._cargar_ventas()

    def _build(self):
        header = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="💰 Ventas y Administración", font=FONT_H1,
                 bg=COLORS["bg_dark"], fg=COLORS["accent"]).pack(side="left")
        tk.Button(header, text="➕ Nueva Venta",
                  font=("Segoe UI", 10, "bold"),
                  bg="#1E8449", fg=COLORS["white"],
                  activebackground=COLORS["accent_green"],
                  relief="flat", bd=0, padx=14, pady=7, cursor="hand2",
                  command=self._abrir_form_nuevo).pack(side="right")

        # Filtros
        filter_frame = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=4)
        filter_frame.pack(fill="x")
        tk.Label(filter_frame, text="🔍", font=("Segoe UI", 13),
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self._cargar_ventas())
        ttk.Entry(filter_frame, textvariable=self.search_var, width=28).pack(side="left", padx=6)

        tk.Label(filter_frame, text="Estado:", font=FONT_BODY,
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left", padx=(16, 4))
        self.estado_var = tk.StringVar()
        self.estado_var.trace("w", lambda *a: self._cargar_ventas())
        ttk.Combobox(filter_frame, textvariable=self.estado_var,
                     values=["", "Pendiente", "Entregado","Cancelado"],
                     width=14, state="readonly").pack(side="left")


        # Footer
        footer = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=8)
        footer.pack(fill="x")
        self.count_label = tk.Label(footer, text="", font=FONT_SMALL,
                                    bg=COLORS["bg_dark"], fg=COLORS["text_muted"])
        self.count_label.pack(side="left")

        for text, cmd, color in [
            ("👁 Ver Detalle",    self._ver_detalle,       COLORS["accent2"]),
            ("✏ Editar Venta", self._editar_venta, "#5D4037"),
            ("💵 Registrar Abono", self._registrar_abono,  "#1E8449"),
            ("✅ Marcar Entregado", self._marcar_entregado, "#1A5276"),
            ("🚫 Cancelar Venta", self._cancelar_venta, "#7A1530"),
        ]:
            tk.Button(footer, text=text, font=("Segoe UI", 10),
                      bg=color, fg=COLORS["white"],
                      relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
                      command=cmd).pack(side="right", padx=4)

        # Tabla — DESPUÉS
        table_frame = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=8)
        table_frame.pack(fill="both", expand=True)

        cols = ("Nro Registro", "Paciente", "Fecha", "Total", "Abono",
                "Saldo", "Estado", "Montura", "Lunas")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=16)
        widths = [140, 180, 100, 90, 90, 90, 110, 160, 160]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w)

        self.tree.tag_configure("pendiente", foreground=COLORS["accent_orange"])
        self.tree.tag_configure("proceso", foreground=COLORS["yellow"])
        self.tree.tag_configure("entregado", foreground=COLORS["accent_green"])
        self.tree.tag_configure("cancelado", foreground=COLORS["text_muted"])

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self._ver_detalle())

    def _cargar_ventas(self):
        self.tree.delete(*self.tree.get_children())
        ventas = obtener_ventas(self.search_var.get(), self.estado_var.get())

        total_ventas = sum(v["total"] for v in ventas)
        total_saldo  = sum(v["saldo"] for v in ventas)

        for v in ventas:
            estado = v["estado_entrega"]
            if estado == "Pendiente":
                tag = "pendiente"
            elif estado == "En proceso":
                tag = "proceso"
            elif estado == "Entregado":
                tag = "entregado"
            else:
                tag = "cancelado"

            self.tree.insert("", "end", iid=str(v["id"]), values=(
                v["numero_registro"], v["paciente_nombre"] or "", v["fecha"],
                f"S/ {v['total']:.2f}", f"S/ {v['abono']:.2f}", f"S/ {v['saldo']:.2f}",
                estado,
                v["montura_descripcion"] or "—", v["lunas_descripcion"] or "—"
            ), tags=(tag,))

        self.count_label.config(
            text=f"{len(ventas)} venta(s)  |  Total: S/ {total_ventas:.2f}  |  Saldo pendiente: S/ {total_saldo:.2f}"
        )

    def _get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección", "Seleccione una venta.")
            return None
        return int(sel[0])

    def _abrir_form_nuevo(self):
        VentaForm(self, self._cargar_ventas)

    def _editar_venta(self):
        vid = self._get_selected_id()
        if not vid:
            return
        v = obtener_venta(vid)
        if v["estado_entrega"] == "Entregado":
            messagebox.showinfo("Info", "No se puede editar una venta ya entregada.")
            return
        if v["estado_entrega"] == "Cancelado":
            messagebox.showinfo("Info", "No se puede editar una venta cancelada.")
            return
        VentaEditForm(self, v, self._cargar_ventas)


    def _ver_detalle(self):
        vid = self._get_selected_id()
        if vid:
            v = obtener_venta(vid)
            if v:
                VentaDetalle(self, v, self._cargar_ventas)

    def _marcar_entregado(self):
        vid = self._get_selected_id()
        if not vid:
            return
        v = obtener_venta(vid)
        if v["estado_entrega"] == "Entregado":
            messagebox.showinfo("Info", "Esta venta ya fue marcada como entregada.")
            return
        if v["estado_entrega"] == "Cancelado":
            messagebox.showinfo("Info", "No se puede entregar una venta cancelada.")
            return
        if v["saldo"] > 0:
            messagebox.showwarning(
                "Saldo Pendiente",
                f"No se puede marcar como entregado.\n\n"
                f"Saldo pendiente: S/ {v['saldo']:.2f}\n\n"
                f"Registre el abono completo antes de entregar."
            )
            return
        if messagebox.askyesno("Confirmar", f"¿Marcar venta {v['numero_registro']} como entregada?"):
            actualizar_estado_entrega(vid, "Entregado")
            self._cargar_ventas()

    def _cancelar_venta(self):
        vid = self._get_selected_id()
        if not vid:
            return
        v = obtener_venta(vid)
        if v["estado_entrega"] == "Entregado":
            messagebox.showinfo("Info", "No se puede cancelar una venta ya entregada.")
            return
        if v["estado_entrega"] == "Cancelado":
            messagebox.showinfo("Info", "Esta venta ya está cancelada.")
            return
        estado_actual = v["estado_entrega"]
        confirmacion = messagebox.askyesno(
            "Confirmar Cancelación",
            f"¿Cancelar la venta {v['numero_registro']}?\n"
            f"Estado actual: {estado_actual}\n"
            f"Paciente: {v['paciente_nombre']}\n\n"
            "Esta acción cambiará el estado a CANCELADO.\n"
            "El stock de la montura NO se repondrá automáticamente.\n"
            "¿Desea continuar?"
        )
        if confirmacion:
            actualizar_estado_entrega(vid, "Cancelado")
            self._cargar_ventas()
            messagebox.showinfo("Cancelado", f"Venta {v['numero_registro']} cancelada.")



    def _registrar_abono(self):
        vid = self._get_selected_id()
        if not vid:
            return
        v = obtener_venta(vid)
        if v["saldo"] <= 0:
            messagebox.showinfo("Info", "Esta venta no tiene saldo pendiente.")
            return
        AbonoDialog(self, v, self._cargar_ventas)


# ─── Formulario de Venta ──────────────────────────────────────────────────────

class VentaForm(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("Registrar Nueva Venta")
        self.geometry("720x700")
        self.configure(bg=COLORS["bg_card"])
        self.grab_set()
        self._selected_montura_id = None
        self._build()

    def _lbl(self, parent, text, row, col, colspan=1, **kw):
        tk.Label(parent, text=text, font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"], **kw).grid(
            row=row, column=col, columnspan=colspan, sticky="w", padx=8, pady=5)

    def _entry(self, parent, row, col, var, width=20):
        e = ttk.Entry(parent, textvariable=var, width=width)
        e.grid(row=row, column=col, sticky="ew", padx=8, pady=5)
        return e

    def _build(self):
        canvas = tk.Canvas(self, bg=COLORS["bg_card"], highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(canvas, bg=COLORS["bg_card"])
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        tk.Label(inner, text="💰 Nueva Venta", font=FONT_H1,
                 bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(pady=(18, 8), padx=20, anchor="w")

        # ── Paciente y receta ─────────────────────────────────────────────────
        pac_frame = tk.LabelFrame(inner, text=" Paciente y Receta ", font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["bg_card"], fg=COLORS["accent"],
                                  labelanchor="nw", padx=16, pady=12)
        pac_frame.pack(fill="x", padx=20, pady=6)
        pac_frame.columnconfigure(1, weight=1)

        self.v_paciente = tk.StringVar()
        self.v_receta   = tk.StringVar()

        self._lbl(pac_frame, "Paciente *:", 0, 0)
        pacientes = obtener_pacientes()
        self.pac_opciones = {f"{p['id']} - {p['nombre']}": p["id"] for p in pacientes}
        self.pac_combo = ttk.Combobox(pac_frame, textvariable=self.v_paciente,
                                      values=list(self.pac_opciones.keys()),
                                      width=34, state="readonly")
        self.pac_combo.grid(row=0, column=1, sticky="ew", padx=8, pady=5)
        self.pac_combo.bind("<<ComboboxSelected>>", self._on_paciente_change)

        self._lbl(pac_frame, "Receta:", 1, 0)
        self.rec_combo = ttk.Combobox(pac_frame, textvariable=self.v_receta, width=34, state="readonly")
        self.rec_combo.grid(row=1, column=1, sticky="ew", padx=8, pady=5)

        self._lbl(pac_frame, "Fecha Venta:", 0, 2)
        self.v_fecha = tk.StringVar()
        from datetime import datetime
        self.v_fecha.set(datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(pac_frame, textvariable=self.v_fecha, width=14).grid(row=0, column=3, padx=8)

        # ── Montura (inventario) ───────────────────────────────────────────────
        mont_frame = tk.LabelFrame(inner, text=" Montura (del Inventario) ", font=("Segoe UI", 10, "bold"),
                                   bg=COLORS["bg_card"], fg=COLORS["accent"],
                                   labelanchor="nw", padx=16, pady=12)
        mont_frame.pack(fill="x", padx=20, pady=6)

        self.v_mont_busq = tk.StringVar()
        self.v_mont_busq.trace("w", lambda *a: self._buscar_monturas())
        tk.Label(mont_frame, text="🔍 Buscar montura:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=0, column=0, sticky="w", padx=8)
        ttk.Entry(mont_frame, textvariable=self.v_mont_busq, width=28).grid(row=0, column=1, padx=8)

        self.mont_list = tk.Listbox(mont_frame, height=5,
                                    bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                                    selectbackground=COLORS["accent2"],
                                    font=FONT_BODY, relief="flat")
        self.mont_list.grid(row=1, column=0, columnspan=4, sticky="ew", padx=8, pady=6)
        self.mont_list.bind("<<ListboxSelect>>", self._on_montura_select)
        mont_frame.columnconfigure(1, weight=1)

        self.v_mont_desc  = tk.StringVar()
        self.v_mont_precio = tk.StringVar(value="0")
        self._lbl(mont_frame, "Descripción:", 2, 0)
        ttk.Entry(mont_frame, textvariable=self.v_mont_desc, width=34).grid(row=2, column=1, sticky="ew", padx=8)
        self._lbl(mont_frame, "Precio montura:", 2, 2)
        ttk.Entry(mont_frame, textvariable=self.v_mont_precio, width=12).grid(row=2, column=3, padx=8)

        self._mont_data = []
        self._buscar_monturas()

        # ── Lunas y biselado ──────────────────────────────────────────────────
        lunas_frame = tk.LabelFrame(inner, text=" Lunas y Servicios ", font=("Segoe UI", 10, "bold"),
                                    bg=COLORS["bg_card"], fg=COLORS["accent"],
                                    labelanchor="nw", padx=16, pady=12)
        lunas_frame.pack(fill="x", padx=20, pady=6)
        lunas_frame.columnconfigure(1, weight=1)
        lunas_frame.columnconfigure(3, weight=1)

        self.v_lunas_desc   = tk.StringVar()
        self.v_lunas_precio = tk.StringVar(value="0")
        self.v_biselado     = tk.StringVar(value="0")

        self._lbl(lunas_frame, "Descripción lunas:", 0, 0)
        ttk.Entry(lunas_frame, textvariable=self.v_lunas_desc, width=28).grid(row=0, column=1, sticky="ew", padx=8)
        self._lbl(lunas_frame, "Precio lunas:", 0, 2)
        ttk.Entry(lunas_frame, textvariable=self.v_lunas_precio, width=12).grid(row=0, column=3, padx=8)

        self._lbl(lunas_frame, "Medición + Biselado:", 1, 0)
        ttk.Entry(lunas_frame, textvariable=self.v_biselado, width=12).grid(row=1, column=1, sticky="w", padx=8)

        # ── Financiero ─────────────────────────────────────────────────────────
        fin_frame = tk.LabelFrame(inner, text=" Financiero ", font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["bg_card"], fg=COLORS["accent"],
                                  labelanchor="nw", padx=16, pady=12)
        fin_frame.pack(fill="x", padx=20, pady=6)

        self.v_total = tk.StringVar(value="0")
        self.v_abono = tk.StringVar(value="0")
        self.v_saldo_label = tk.StringVar(value="S/ 0.00")

        self._lbl(fin_frame, "Total S/:", 0, 0)
        ttk.Entry(fin_frame, textvariable=self.v_total, width=14).grid(row=0, column=1, padx=8)

        self._lbl(fin_frame, "Abono / A cuenta:", 0, 2)
        abono_e = ttk.Entry(fin_frame, textvariable=self.v_abono, width=14)
        abono_e.grid(row=0, column=3, padx=8)
        abono_e.bind("<KeyRelease>", self._calc_saldo)

        self._lbl(fin_frame, "Saldo pendiente:", 1, 0)
        tk.Label(fin_frame, textvariable=self.v_saldo_label, font=("Segoe UI", 13, "bold"),
                 bg=COLORS["bg_card"], fg=COLORS["accent_red"]).grid(row=1, column=1, padx=8, sticky="w")

        tk.Button(fin_frame, text="🔢 Calcular Total",
                  font=("Segoe UI", 10), bg=COLORS["accent2"], fg=COLORS["white"],
                  relief="flat", bd=0, padx=10, pady=5, cursor="hand2",
                  command=self._auto_calcular).grid(row=1, column=2, padx=8, columnspan=2)

        # Estado y obs
        extra = tk.Frame(inner, bg=COLORS["bg_card"], padx=20, pady=8)
        extra.pack(fill="x")
        self.v_estado = tk.StringVar(value="Pendiente")
        tk.Label(extra, text="Estado entrega:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=0, column=0, sticky="w", padx=8)
        ttk.Combobox(extra, textvariable=self.v_estado,
                     values=["Pendiente", "Entregado"], width=16, state="readonly").grid(row=0, column=1, padx=8)

        tk.Label(extra, text="Observaciones:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=1, column=0, sticky="nw", padx=8, pady=6)
        self.obs_text = tk.Text(extra, height=2, width=50,
                                bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                                insertbackground=COLORS["accent"],
                                relief="flat", font=FONT_BODY, padx=6, pady=4)
        self.obs_text.grid(row=1, column=1, columnspan=3, padx=8, pady=6, sticky="ew")

        # Botones
        btn_frame = tk.Frame(inner, bg=COLORS["bg_card"])
        btn_frame.pack(fill="x", padx=20, pady=16)
        tk.Button(btn_frame, text="💾 Registrar Venta",
                  font=("Segoe UI", 11, "bold"),
                  bg="#1E8449", fg=COLORS["white"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self._guardar).pack(side="right", padx=4)
        tk.Button(btn_frame, text="Cancelar",
                  font=("Segoe UI", 11),
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self.destroy).pack(side="right", padx=4)

    def _buscar_monturas(self):
        self.mont_list.delete(0, "end")
        busqueda = self.v_mont_busq.get()
        productos = obtener_productos(busqueda=busqueda)
        self._mont_data = productos
        for p in productos:
            self.mont_list.insert("end", f"{p['codigo_barras']} | {p['marca']} {p['modelo']} | {p['color']} | S/ {p['precio']:.2f} | Stock: {p['stock']}")

    def _on_montura_select(self, event):
        sel = self.mont_list.curselection()
        if sel:
            p = self._mont_data[sel[0]]
            self._selected_montura_id = p["id"]
            self.v_mont_desc.set(f"{p['marca']} {p['modelo']} {p['color']}")
            self.v_mont_precio.set(str(p["precio"]))


    def _on_paciente_change(self, event):
        pac_str = self.v_paciente.get()
        pid = self.pac_opciones.get(pac_str)
        if pid:
            recetas = obtener_recetas_paciente(pid)
            opts = [f"{r['id']} — {r['fecha']} ({r['tipo_vision'] or 'N/D'}) | {r['material_luna'] or 'Sin material'}"
                    for r in recetas]
            self.rec_combo["values"] = opts
            self._receta_data = recetas
            # Vincular selección de receta para auto-rellenar precio lunas
            self.rec_combo.bind("<<ComboboxSelected>>", self._on_receta_change)

    def _on_receta_change(self, event):
        """Auto-rellena el precio de lunas y descripción desde la receta seleccionada."""
        if not hasattr(self, "_receta_data") or not self.v_receta.get():
            return
        idx = self.rec_combo.current()
        if idx >= 0 and idx < len(self._receta_data):
            r = self._receta_data[idx]
            precio = r.get("precio_lunas") or 0
            if precio and precio > 0:
                self.v_lunas_precio.set(f"{precio:.2f}")
            material = r.get("material_luna") or ""
            tipo = r.get("tipo_vision") or ""
            if material or tipo:
                self.v_lunas_desc.set(f"{material} {tipo}".strip())

    def _auto_calcular(self):
        try:
            t = (float(self.v_mont_precio.get() or 0) +
                 float(self.v_lunas_precio.get() or 0) +
                 float(self.v_biselado.get() or 0))
            self.v_total.set(f"{t:.2f}")
            self._calc_saldo()
        except ValueError:
            pass

    def _calc_saldo(self, event=None):
        try:
            t = float(self.v_total.get() or 0)
            a = float(self.v_abono.get() or 0)
            self.v_saldo_label.set(f"S/ {max(t - a, 0):.2f}")
        except ValueError:
            pass

    def _guardar(self):
        if not self.v_paciente.get():
            messagebox.showerror("Error", "Seleccione un paciente.", parent=self)
            return
        pac_str = self.v_paciente.get()
        paciente_id = self.pac_opciones.get(pac_str)

        receta_id = None
        if self.v_receta.get() and hasattr(self, "_receta_data"):
            idx = self.rec_combo["values"].index(self.v_receta.get()) if self.v_receta.get() in self.rec_combo["values"] else -1
            if idx >= 0 and idx < len(self._receta_data):
                receta_id = self._receta_data[idx]["id"]


        # Validar que abono no supere el total
        try:
            total = float(self.v_total.get() or 0)
            abono = float(self.v_abono.get() or 0)
        except ValueError:
            total, abono = 0, 0

        if abono > total:
            messagebox.showwarning(
                "Abono Inválido",
                f"El abono (S/ {abono:.2f}) no puede ser mayor al total (S/ {total:.2f}).",
                parent=self
            )
            return

        # Validar stock de montura seleccionada

        if self._selected_montura_id:
            from modules.database import obtener_producto
            producto = obtener_producto(self._selected_montura_id)
            if producto and producto["stock"] <= 0:
                messagebox.showerror(
                    "Sin Stock",
                    f"No se puede registrar la venta.\n\n"
                    f"La montura '{producto['marca']} {producto['modelo']}' "
                    f"no tiene stock disponible.\n\n"
                    f"Seleccione otra montura o actualice el stock en Inventario.",
                    parent=self
                )
                return

        if self.v_estado.get() == "Entregado":
            try:
                total = float(self.v_total.get() or 0)
                abono = float(self.v_abono.get() or 0)
            except ValueError:
                total, abono = 0, 0
            if abono < total:
                messagebox.showwarning(
                    "Pago Incompleto",
                    f"No se puede registrar como Entregado.\n\n"
                    f"Total: S/ {total:.2f}\n"
                    f"Abono: S/ {abono:.2f}\n"
                    f"Saldo pendiente: S/ {total - abono:.2f}\n\n"
                    f"Cambie el estado a 'Pendiente' o complete el pago.",
                    parent=self
                )
                return

        if not validar_fecha(self.v_fecha.get()):
            messagebox.showerror(
                "Fecha Inválida",
                "El formato de fecha debe ser YYYY-MM-DD.\nEjemplo: 2025-01-30",
                parent=self
            )
            return

        datos = {
            "paciente_id":          paciente_id,
            "receta_id":            receta_id,
            "fecha":                self.v_fecha.get(),
            "montura_id":           self._selected_montura_id,
            "montura_descripcion":  self.v_mont_desc.get(),
            "montura_precio":       float(self.v_mont_precio.get() or 0),
            "lunas_descripcion":    self.v_lunas_desc.get(),
            "lunas_precio":         float(self.v_lunas_precio.get() or 0),
            "medicion_biselado":    float(self.v_biselado.get() or 0),
            "total":                total,
            "abono":                abono,
            "estado_entrega":       self.v_estado.get(),
            "observaciones":        self.obs_text.get("1.0", "end").strip(),
        }

        vid, numero = crear_venta(datos)
        messagebox.showinfo("Éxito", f"Venta registrada: {numero}", parent=self)
        self.callback()
        self.destroy()


# ─── Detalle de Venta ─────────────────────────────────────────────────────────

class VentaDetalle(tk.Toplevel):
    def __init__(self, parent, venta, callback):
        super().__init__(parent)
        self.venta = venta
        self.callback = callback
        self.title(f"Detalle de Venta — {venta['numero_registro']}")
        self.geometry("580x560")
        self.configure(bg=COLORS["bg_card"])
        self.grab_set()
        self._build()

    def _row(self, parent, label, value, row, color=None):
        tk.Label(parent, text=label, font=("Segoe UI", 10, "bold"),
                 bg=COLORS["bg_input"], fg=COLORS["text_secondary"]).grid(
            row=row, column=0, sticky="w", padx=12, pady=5)
        tk.Label(parent, text=str(value) if value is not None else "—",
                 font=FONT_BODY, bg=COLORS["bg_input"],
                 fg=color or COLORS["text_primary"]).grid(
            row=row, column=1, sticky="w", padx=12, pady=5)

    def _build(self):
        v = self.venta
        tk.Label(self, text=f"📄 {v['numero_registro']}", font=FONT_H1,
                 bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(pady=16, padx=20, anchor="w")

        info = tk.LabelFrame(self, text=" Información ", font=("Segoe UI", 10, "bold"),
                             bg=COLORS["bg_input"], fg=COLORS["accent"],
                             labelanchor="nw", padx=12, pady=8)
        info.pack(fill="x", padx=20, pady=6)
        info.columnconfigure(1, weight=1)
        self._row(info, "Paciente:",    v["paciente_nombre"], 0)
        self._row(info, "Fecha:",       v["fecha"], 1)
        self._row(info, "Montura:",     v["montura_descripcion"], 2)
        self._row(info, "Lunas:",       v["lunas_descripcion"], 3)
        self._row(info, "Med+Biselado:", f"S/ {v['medicion_biselado']:.2f}", 4)
        self._row(info, "Estado:",      v["estado_entrega"], 5,
                  COLORS["accent_orange"] if v["estado_entrega"] == "Pendiente" else COLORS["accent_green"])

        fin = tk.LabelFrame(self, text=" Financiero ", font=("Segoe UI", 10, "bold"),
                            bg=COLORS["bg_input"], fg=COLORS["accent"],
                            labelanchor="nw", padx=12, pady=8)
        fin.pack(fill="x", padx=20, pady=6)
        fin.columnconfigure(1, weight=1)
        self._row(fin, "Total:",   f"S/ {v['total']:.2f}", 0)
        self._row(fin, "Abonado:", f"S/ {v['abono']:.2f}", 1, COLORS["accent_green"])
        self._row(fin, "Saldo:",   f"S/ {v['saldo']:.2f}", 2, COLORS["accent_red"])

        # Historial de abonos
        abonos = obtener_abonos(v["id"])
        if abonos:
            ab_frame = tk.LabelFrame(self, text=" Historial de Abonos ", font=("Segoe UI", 10, "bold"),
                                     bg=COLORS["bg_input"], fg=COLORS["accent"],
                                     labelanchor="nw", padx=12, pady=8)
            ab_frame.pack(fill="x", padx=20, pady=6)
            for a in abonos:
                tk.Label(ab_frame,
                         text=f"• {a['fecha']}  —  S/ {a['monto']:.2f}  {a['observacion'] or ''}",
                         font=FONT_SMALL, bg=COLORS["bg_input"], fg=COLORS["text_primary"]).pack(anchor="w")

        tk.Button(self, text="Cerrar", font=FONT_BODY,
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self.destroy).pack(pady=16)


# ─── Diálogo de Abono ─────────────────────────────────────────────────────────

class AbonoDialog(tk.Toplevel):
    def __init__(self, parent, venta, callback):
        super().__init__(parent)
        self.venta = venta
        self.callback = callback
        self.title("Registrar Abono")
        self.geometry("360x240")
        self.configure(bg=COLORS["bg_card"])
        self.resizable(False, False)
        self.grab_set()
        self._build()

    def _build(self):
        v = self.venta
        tk.Label(self, text="💵 Registrar Abono", font=FONT_H1,
                 bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(pady=16, padx=20, anchor="w")
        tk.Label(self, text=f"Saldo actual: S/ {v['saldo']:.2f}",
                 font=FONT_BODY, bg=COLORS["bg_card"], fg=COLORS["accent_orange"]).pack(padx=20, anchor="w")

        form = tk.Frame(self, bg=COLORS["bg_card"], padx=20, pady=12)
        form.pack(fill="x")

        tk.Label(form, text="Monto a abonar: S/", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=0, column=0, sticky="w", pady=6)
        self.v_monto = tk.StringVar()
        ttk.Entry(form, textvariable=self.v_monto, width=14).grid(row=0, column=1, padx=8)

        tk.Label(form, text="Observación:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(row=1, column=0, sticky="w", pady=6)
        self.v_obs = tk.StringVar()
        ttk.Entry(form, textvariable=self.v_obs, width=22).grid(row=1, column=1, padx=8)

        btn_frame = tk.Frame(self, bg=COLORS["bg_card"])
        btn_frame.pack(fill="x", padx=20, pady=12)
        tk.Button(btn_frame, text="💾 Guardar Abono",
                  font=("Segoe UI", 11, "bold"),
                  bg="#1E8449", fg=COLORS["white"],
                  relief="flat", bd=0, padx=16, pady=7, cursor="hand2",
                  command=self._guardar).pack(side="right", padx=4)
        tk.Button(btn_frame, text="Cancelar",
                  font=("Segoe UI", 11),
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=16, pady=7, cursor="hand2",
                  command=self.destroy).pack(side="right")

    def _guardar(self):
        try:
            monto = float(self.v_monto.get())
        except ValueError:
            messagebox.showerror("Error", "Ingrese un monto válido.", parent=self)
            return
        if monto <= 0:
            messagebox.showerror("Error", "El monto debe ser mayor a 0.", parent=self)
            return
        if monto > self.venta["saldo"]:
            messagebox.showerror("Error", "El abono supera el saldo pendiente.", parent=self)
            return
        registrar_abono(self.venta["id"], monto, self.v_obs.get())
        messagebox.showinfo("Éxito", f"Abono de S/ {monto:.2f} registrado.", parent=self)
        self.callback()
        self.destroy()


# ─── Formulario de Edición de Venta ──────────────────────────────────────────

class VentaEditForm(tk.Toplevel):
    def __init__(self, parent, venta, callback):
        super().__init__(parent)
        self.venta = venta
        self.callback = callback
        self._selected_montura_id = venta.get("montura_id")
        self.title(f"Editar Venta — {venta['numero_registro']}")
        self.geometry("720x680")
        self.configure(bg=COLORS["bg_card"])
        self.grab_set()
        self._build()
        self._cargar_datos()

    def _lbl(self, parent, text, row, col, **kw):
        tk.Label(parent, text=text, font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"], **kw).grid(
            row=row, column=col, sticky="w", padx=8, pady=5)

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

        tk.Label(inner, text=f"✏ Editar Venta — {self.venta['numero_registro']}",
                 font=FONT_H1, bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(
            pady=(18, 4), padx=20, anchor="w")
        tk.Label(inner, text=f"Paciente: {self.venta['paciente_nombre']}",
                 font=FONT_BODY, bg=COLORS["bg_card"],
                 fg=COLORS["text_secondary"]).pack(padx=20, anchor="w", pady=(0, 8))

        # ── Receta y fecha ────────────────────────────────────────────────────
        rec_frame = tk.LabelFrame(inner, text=" Receta y Fecha ",
                                  font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["bg_card"], fg=COLORS["accent"],
                                  labelanchor="nw", padx=16, pady=12)
        rec_frame.pack(fill="x", padx=20, pady=6)
        rec_frame.columnconfigure(1, weight=1)

        self._lbl(rec_frame, "Receta:", 0, 0)
        self.v_receta = tk.StringVar()
        self.rec_combo = ttk.Combobox(rec_frame, textvariable=self.v_receta,
                                      width=40, state="readonly")
        self.rec_combo.grid(row=0, column=1, sticky="ew", padx=8)
        self._receta_data = []

        self._lbl(rec_frame, "Fecha:", 0, 2)
        self.v_fecha = tk.StringVar()
        ttk.Entry(rec_frame, textvariable=self.v_fecha, width=14).grid(
            row=0, column=3, padx=8)

        # ── Montura ───────────────────────────────────────────────────────────
        mont_frame = tk.LabelFrame(inner, text=" Montura ",
                                   font=("Segoe UI", 10, "bold"),
                                   bg=COLORS["bg_card"], fg=COLORS["accent"],
                                   labelanchor="nw", padx=16, pady=12)
        mont_frame.pack(fill="x", padx=20, pady=6)
        mont_frame.columnconfigure(1, weight=1)

        self.v_mont_busq = tk.StringVar()
        self.v_mont_busq.trace("w", lambda *a: self._buscar_monturas())
        self._lbl(mont_frame, "🔍 Buscar:", 0, 0)
        ttk.Entry(mont_frame, textvariable=self.v_mont_busq, width=28).grid(
            row=0, column=1, padx=8)

        self.mont_list = tk.Listbox(mont_frame, height=4,
                                    bg=COLORS["bg_input"],
                                    fg=COLORS["text_primary"],
                                    selectbackground=COLORS["accent2"],
                                    font=FONT_BODY, relief="flat")
        self.mont_list.grid(row=1, column=0, columnspan=4,
                            sticky="ew", padx=8, pady=6)
        self.mont_list.bind("<<ListboxSelect>>", self._on_montura_select)
        self._mont_data = []
        self._buscar_monturas()

        self.v_mont_desc   = tk.StringVar()
        self.v_mont_precio = tk.StringVar(value="0")
        self._lbl(mont_frame, "Descripción:", 2, 0)
        ttk.Entry(mont_frame, textvariable=self.v_mont_desc, width=34).grid(
            row=2, column=1, sticky="ew", padx=8)
        self._lbl(mont_frame, "Precio S/:", 2, 2)
        ttk.Entry(mont_frame, textvariable=self.v_mont_precio, width=12).grid(
            row=2, column=3, padx=8)

        # ── Lunas ─────────────────────────────────────────────────────────────
        lunas_frame = tk.LabelFrame(inner, text=" Lunas y Servicios ",
                                    font=("Segoe UI", 10, "bold"),
                                    bg=COLORS["bg_card"], fg=COLORS["accent"],
                                    labelanchor="nw", padx=16, pady=12)
        lunas_frame.pack(fill="x", padx=20, pady=6)
        lunas_frame.columnconfigure(1, weight=1)

        self.v_lunas_desc   = tk.StringVar()
        self.v_lunas_precio = tk.StringVar(value="0")
        self.v_biselado     = tk.StringVar(value="0")

        self._lbl(lunas_frame, "Descripción lunas:", 0, 0)
        ttk.Entry(lunas_frame, textvariable=self.v_lunas_desc, width=28).grid(
            row=0, column=1, sticky="ew", padx=8)
        self._lbl(lunas_frame, "Precio S/:", 0, 2)
        ttk.Entry(lunas_frame, textvariable=self.v_lunas_precio, width=12).grid(
            row=0, column=3, padx=8)

        self._lbl(lunas_frame, "Medición + Biselado:", 1, 0)
        ttk.Entry(lunas_frame, textvariable=self.v_biselado, width=12).grid(
            row=1, column=1, sticky="w", padx=8)

        # ── Financiero ────────────────────────────────────────────────────────
        fin_frame = tk.LabelFrame(inner, text=" Financiero ",
                                  font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["bg_card"], fg=COLORS["accent"],
                                  labelanchor="nw", padx=16, pady=12)
        fin_frame.pack(fill="x", padx=20, pady=6)

        self.v_total = tk.StringVar(value="0")
        self.v_saldo_label = tk.StringVar(value="S/ 0.00")

        self._lbl(fin_frame, "Total S/:", 0, 0)
        ttk.Entry(fin_frame, textvariable=self.v_total, width=14).grid(
            row=0, column=1, padx=8)

        self._lbl(fin_frame, "Abono registrado:", 0, 2)
        tk.Label(fin_frame, textvariable=self.v_saldo_label,
                 font=("Segoe UI", 11, "bold"),
                 bg=COLORS["bg_card"],
                 fg=COLORS["accent_green"]).grid(row=0, column=3, padx=8)

        tk.Button(fin_frame, text="🔢 Recalcular Total",
                  font=("Segoe UI", 10), bg=COLORS["accent2"],
                  fg=COLORS["white"], relief="flat", bd=0,
                  padx=10, pady=5, cursor="hand2",
                  command=self._auto_calcular).grid(
            row=1, column=0, columnspan=2, padx=8, pady=6, sticky="w")

        # ── Observaciones ─────────────────────────────────────────────────────
        obs_frame = tk.LabelFrame(inner, text=" Observaciones ",
                                  font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["bg_card"], fg=COLORS["accent"],
                                  labelanchor="nw", padx=16, pady=8)
        obs_frame.pack(fill="x", padx=20, pady=6)
        self.obs_text = tk.Text(obs_frame, height=3, width=60,
                                bg=COLORS["bg_input"],
                                fg=COLORS["text_primary"],
                                insertbackground=COLORS["accent"],
                                relief="flat", font=FONT_BODY,
                                padx=6, pady=4)
        self.obs_text.pack(fill="x")

        # ── Botones ───────────────────────────────────────────────────────────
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

    def _buscar_monturas(self):
        self.mont_list.delete(0, "end")
        productos = obtener_productos(busqueda=self.v_mont_busq.get())
        self._mont_data = productos
        for p in productos:
            self.mont_list.insert(
                "end",
                f"{p['codigo_barras']} | {p['marca']} {p['modelo']} | "
                f"{p['color']} | S/ {p['precio']:.2f} | Stock: {p['stock']}"
            )

    def _on_montura_select(self, event):
        sel = self.mont_list.curselection()
        if sel:
            p = self._mont_data[sel[0]]
            self._selected_montura_id = p["id"]
            self.v_mont_desc.set(f"{p['marca']} {p['modelo']} {p['color']}")
            self.v_mont_precio.set(str(p["precio"]))

    def _auto_calcular(self):
        try:
            t = (float(self.v_mont_precio.get() or 0) +
                 float(self.v_lunas_precio.get() or 0) +
                 float(self.v_biselado.get() or 0))
            self.v_total.set(f"{t:.2f}")
        except ValueError:
            pass

    def _cargar_datos(self):
        v = self.venta
        self.v_fecha.set(v.get("fecha", ""))
        self.v_mont_desc.set(v.get("montura_descripcion", ""))
        self.v_mont_precio.set(str(v.get("montura_precio", 0)))
        self.v_lunas_desc.set(v.get("lunas_descripcion", ""))
        self.v_lunas_precio.set(str(v.get("lunas_precio", 0)))
        self.v_biselado.set(str(v.get("medicion_biselado", 0)))
        self.v_total.set(str(v.get("total", 0)))
        self.v_saldo_label.set(f"S/ {v.get('abono', 0):.2f} abonado")
        if v.get("observaciones"):
            self.obs_text.insert("1.0", v["observaciones"])

        # Cargar recetas del paciente
        recetas = obtener_recetas_paciente(v["paciente_id"])
        self._receta_data = recetas
        opts = [
            f"{r['id']} — {r['fecha']} ({r['tipo_vision'] or 'N/D'}) | "
            f"{r['material_luna'] or 'Sin material'}"
            for r in recetas
        ]
        self.rec_combo["values"] = opts
        # Seleccionar la receta actual si existe
        if v.get("receta_id"):
            for i, r in enumerate(recetas):
                if r["id"] == v["receta_id"]:
                    self.rec_combo.current(i)
                    break

    def _guardar(self):
        try:
            total = float(self.v_total.get() or 0)
        except ValueError:
            messagebox.showerror("Error", "El total debe ser un número.", parent=self)
            return

        receta_id = None
        if self.v_receta.get() and self._receta_data:
            idx = self.rec_combo.current()
            if idx >= 0:
                receta_id = self._receta_data[idx]["id"]

        datos = {
            "receta_id":           receta_id,
            "fecha":               self.v_fecha.get(),
            "montura_id":          self._selected_montura_id,
            "montura_descripcion": self.v_mont_desc.get(),
            "montura_precio":      float(self.v_mont_precio.get() or 0),
            "lunas_descripcion":   self.v_lunas_desc.get(),
            "lunas_precio":        float(self.v_lunas_precio.get() or 0),
            "medicion_biselado":   float(self.v_biselado.get() or 0),
            "total":               total,
            "abono_actual":        self.venta.get("abono", 0),
            "observaciones":       self.obs_text.get("1.0", "end").strip(),
        }
        actualizar_venta(self.venta["id"], datos)
        messagebox.showinfo("Éxito", "Venta actualizada correctamente.", parent=self)
        self.callback()
        self.destroy()

