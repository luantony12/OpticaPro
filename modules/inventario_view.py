"""
Módulo de Inventario - Vista
"""

import tkinter as tk
from tkinter import ttk, messagebox
from modules.database import (crear_producto, obtener_productos, obtener_producto,
                               actualizar_producto, eliminar_producto,
                               alertas_bajo_stock, CATEGORIAS)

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


class InventarioFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_dark"])
        self.app = app
        self._build()
        self._cargar_productos()

    def _build(self):
        # Header
        header = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="📦 Inventario", font=FONT_H1,
                 bg=COLORS["bg_dark"], fg=COLORS["accent"]).pack(side="left")

        for text, cmd, color in [
            ("➕ Nuevo Producto",  self._abrir_form_nuevo, COLORS["accent2"]),
            ("⚠ Alertas Stock",   self._ver_alertas,      "#7D6608"),
            ("📊 Reporte",        self._ver_reporte,      "#1A5276"),
        ]:
            tk.Button(header, text=text, font=("Segoe UI", 10, "bold"),
                      bg=color, fg=COLORS["white"],
                      relief="flat", bd=0, padx=12, pady=7, cursor="hand2",
                      command=cmd).pack(side="right", padx=4)

        # Filtros
        filter_frame = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=4)
        filter_frame.pack(fill="x")

        tk.Label(filter_frame, text="🔍", font=("Segoe UI", 13),
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self._cargar_productos())
        ttk.Entry(filter_frame, textvariable=self.search_var, width=26).pack(side="left", padx=6)

        tk.Label(filter_frame, text="Categoría:", font=FONT_BODY,
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left", padx=(16, 4))
        self.cat_var = tk.StringVar()
        self.cat_var.trace("w", lambda *a: self._cargar_productos())
        ttk.Combobox(filter_frame, textvariable=self.cat_var,
                     values=[""] + CATEGORIAS, width=26, state="readonly").pack(side="left")

        # Footer — ANTES que la tabla
        footer = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=8)
        footer.pack(side="bottom", fill="x")

        self.count_label = tk.Label(footer, text="", font=FONT_SMALL,
                                    bg=COLORS["bg_dark"], fg=COLORS["text_muted"])
        self.count_label.pack(side="left")

        for text, cmd, color in [
            ("✏ Editar", self._editar_seleccionado, COLORS["accent2"]),
            ("🗑 Eliminar", self._eliminar_seleccionado, "#7A1530"),
            ("📋 Copiar Código", self._copiar_codigo, "#1A5276"),
        ]:
            tk.Button(footer, text=text, font=("Segoe UI", 10),
                      bg=color, fg=COLORS["white"],
                      relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
                      command=cmd).pack(side="right", padx=4)

        # Leyenda
        leg = tk.Frame(footer, bg=COLORS["bg_dark"])
        leg.pack(side="left", padx=20)
        for color, label in [(COLORS["accent_red"], "Sin stock"),
                             (COLORS["yellow"], "Bajo stock")]:
            tk.Label(leg, text="■", font=("Segoe UI", 12),
                     bg=COLORS["bg_dark"], fg=color).pack(side="left")
            tk.Label(leg, text=label + "  ", font=FONT_SMALL,
                     bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left")

        # Tabla — DESPUÉS
        table_frame = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=8)
        table_frame.pack(fill="both", expand=True)

        cols = ("ID", "Código", "Categoría", "Marca", "Modelo", "Color",
                "Precio", "Stock", "Mín", "Proveedor", "Fecha Ingreso")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=18)
        widths = [45, 100, 200, 110, 110, 90, 80, 60, 50, 120, 110]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort_by(c))
            self.tree.column(col, width=w)

        self.tree.tag_configure("sin_stock", background="#3D1A1A", foreground=COLORS["accent_red"])
        self.tree.tag_configure("bajo_stock", background="#3D2E00", foreground=COLORS["yellow"])
        self.tree.tag_configure("ok_stock", foreground=COLORS["text_primary"])

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self._editar_seleccionado())

        self._sort_col = None
        self._sort_rev = False

    def _cargar_productos(self):
        self.tree.delete(*self.tree.get_children())
        productos = obtener_productos(self.search_var.get(), self.cat_var.get())
        total_val = 0
        for p in productos:
            if p["stock"] == 0:
                tag = "sin_stock"
            elif p["stock"] <= p["stock_minimo"]:
                tag = "bajo_stock"
            else:
                tag = "ok_stock"
            total_val += p["precio"] * p["stock"]
            self.tree.insert("", "end", iid=str(p["id"]), values=(
                p["id"], p["codigo_barras"], p["categoria"],
                p["marca"] or "", p["modelo"] or "", p["color"] or "",
                f"S/ {p['precio']:.2f}", p["stock"], p["stock_minimo"],
                p["proveedor"] or "", p["fecha_ingreso"] or ""
            ), tags=(tag,))
        self.count_label.config(
            text=f"{len(productos)} producto(s)  |  Valor inventario: S/ {total_val:.2f}"
        )

    def _sort_by(self, col):
        data = [(self.tree.set(item, col), item) for item in self.tree.get_children("")]
        self._sort_rev = not self._sort_rev if self._sort_col == col else False
        self._sort_col = col
        data.sort(reverse=self._sort_rev, key=lambda x: x[0])
        for idx, (_, item) in enumerate(data):
            self.tree.move(item, "", idx)

    def _get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección", "Seleccione un producto.")
            return None
        return int(sel[0])

    def _abrir_form_nuevo(self):
        ProductoForm(self, None, self._cargar_productos)

    def _editar_seleccionado(self):
        pid = self._get_selected_id()
        if pid:
            ProductoForm(self, pid, self._cargar_productos)

    def _eliminar_seleccionado(self):
        pid = self._get_selected_id()
        if not pid:
            return
        p = obtener_producto(pid)
        if messagebox.askyesno("Confirmar", f"¿Eliminar '{p['marca']} {p['modelo']}'?"):
            try:
                eliminar_producto(pid)
                self._cargar_productos()
            except Exception as e:
                messagebox.showerror("Error", f"No se puede eliminar: {e}")

    def _copiar_codigo(self):
        pid = self._get_selected_id()
        if pid:
            p = obtener_producto(pid)
            if p:
                self.clipboard_clear()
                self.clipboard_append(p["codigo_barras"])
                messagebox.showinfo("Copiado", f"Código copiado: {p['codigo_barras']}")

    def _ver_alertas(self):
        AlertasStockWindow(self)

    def _ver_reporte(self):
        ReporteInventarioWindow(self)


# ─── Formulario de Producto ───────────────────────────────────────────────────


class ProductoForm(tk.Toplevel):
    def __init__(self, parent, producto_id, callback):
        super().__init__(parent)
        self.producto_id = producto_id
        self.callback = callback
        self.title("Nuevo Producto" if not producto_id else "Editar Producto")
        self.geometry("580x620")
        self.configure(bg=COLORS["bg_card"])
        self.resizable(False, True)
        self.grab_set()
        self._build()
        if producto_id:
            self._cargar_datos()

    def _lbl_entry(self, parent, label, row, var, width=26, **kw):
        tk.Label(parent, text=label, font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=row, column=0, sticky="w", padx=12, pady=6)
        e = ttk.Entry(parent, textvariable=var, width=width, **kw)
        e.grid(row=row, column=1, sticky="ew", padx=12, pady=6)
        return e

    def _build(self):
        # Canvas con scroll
        canvas = tk.Canvas(self, bg=COLORS["bg_card"], highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=COLORS["bg_card"])
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")))
        inner.columnconfigure(1, weight=1)

        tk.Label(inner, text="📦 Datos del Producto", font=FONT_H1,
                 bg=COLORS["bg_card"], fg=COLORS["accent"]).grid(
            row=0, column=0, columnspan=3, pady=(18, 8), padx=12, sticky="w")

        self.v_cat       = tk.StringVar()
        self.v_marca     = tk.StringVar()
        self.v_modelo    = tk.StringVar()
        self.v_color     = tk.StringVar()
        self.v_precio    = tk.StringVar()
        self.v_costo     = tk.StringVar()
        self.v_stock     = tk.StringVar(value="0")
        self.v_stock_min = tk.StringVar(value="3")
        self.v_proveedor = tk.StringVar()
        self.v_codigo    = tk.StringVar()

        tk.Label(inner, text="Categoría *:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=1, column=0, sticky="w", padx=12, pady=6)
        ttk.Combobox(inner, textvariable=self.v_cat, values=CATEGORIAS,
                     width=30, state="readonly").grid(
            row=1, column=1, sticky="ew", padx=12, pady=6)

        tk.Label(inner, text="Código de Barras:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=2, column=0, sticky="w", padx=12, pady=6)
        ttk.Entry(inner, textvariable=self.v_codigo, width=26).grid(
            row=2, column=1, sticky="ew", padx=12, pady=6)
        if not self.producto_id:
            tk.Button(inner, text="🔄 Generar",
                      font=("Segoe UI", 9), bg=COLORS["accent2"],
                      fg=COLORS["white"], relief="flat", bd=0,
                      padx=8, pady=3, cursor="hand2",
                      command=self._gen_codigo).grid(row=2, column=2, padx=4)

        self._lbl_entry(inner, "Marca:",               3, self.v_marca)
        self._lbl_entry(inner, "Modelo:",              4, self.v_modelo)
        self._lbl_entry(inner, "Color / Estilo:",      5, self.v_color)
        self._lbl_entry(inner, "Precio Venta S/:",   6, self.v_precio)
        self._lbl_entry(inner, "Costo Adquirido S/:",  7, self.v_costo)
        self._lbl_entry(inner, "Stock actual:",        8, self.v_stock, width=10)
        self._lbl_entry(inner, "Stock mínimo:",        9, self.v_stock_min, width=10)
        self._lbl_entry(inner, "Proveedor:",          10, self.v_proveedor)

        tk.Label(inner, text="Descripción:", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).grid(
            row=11, column=0, sticky="nw", padx=12, pady=6)
        self.desc_text = tk.Text(inner, height=3, width=28,
                                 bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                                 insertbackground=COLORS["accent"],
                                 relief="flat", font=FONT_BODY, padx=6, pady=4)
        self.desc_text.grid(row=11, column=1, sticky="ew", padx=12, pady=6)

        # Botones — dentro del inner para que el scroll los incluya
        btn_frame = tk.Frame(inner, bg=COLORS["bg_card"])
        btn_frame.grid(row=12, column=0, columnspan=3,
                       sticky="ew", padx=12, pady=20)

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

        if not self.producto_id:
            self._gen_codigo()

    def _gen_codigo(self):
        from modules.database import generar_codigo_barras
        self.v_codigo.set(generar_codigo_barras())

    def _cargar_datos(self):
        p = obtener_producto(self.producto_id)
        if p:
            self.v_cat.set(p["categoria"] or "")
            self.v_codigo.set(p["codigo_barras"] or "")
            self.v_marca.set(p["marca"] or "")
            self.v_modelo.set(p["modelo"] or "")
            self.v_color.set(p["color"] or "")
            self.v_precio.set(str(p["precio"] or ""))
            self.v_costo.set(str(p["costo_adquirido"] or ""))
            self.v_stock.set(str(p["stock"] or 0))
            self.v_stock_min.set(str(p["stock_minimo"] or 3))
            self.v_proveedor.set(p["proveedor"] or "")
            self.desc_text.insert("1.0", p["descripcion"] or "")

    def _guardar(self):
        if not self.v_cat.get():
            messagebox.showerror("Error", "Seleccione una categoría.", parent=self)
            return
        try:
            precio = float(self.v_precio.get())
            stock = int(self.v_stock.get() or 0)
            stock_min = int(self.v_stock_min.get() or 3)
        except ValueError:
            messagebox.showerror("Error", "Precio y stock deben ser numéricos.", parent=self)
            return
        try:
            costo = float(self.v_costo.get() or 0)
        except ValueError:
            costo = 0.0

        datos = {
            "codigo_barras":   self.v_codigo.get().strip(),
            "categoria":       self.v_cat.get(),
            "marca":           self.v_marca.get().strip(),
            "modelo":          self.v_modelo.get().strip(),
            "color":           self.v_color.get().strip(),
            "precio":          precio,
            "costo_adquirido": costo,
            "stock":           stock,
            "stock_minimo":    stock_min,
            "proveedor":       self.v_proveedor.get().strip(),
            "descripcion":     self.desc_text.get("1.0", "end").strip(),
        }

        if self.producto_id:
            try:
                actualizar_producto(self.producto_id, datos)
                self.callback()
                self.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=self)
        else:
            try:
                crear_producto(datos)
                self.callback()
                self.destroy()
            except Exception as e:
                if "UNIQUE" in str(e):
                    messagebox.showerror(
                        "Código Duplicado",
                        f"El código de barras '{datos['codigo_barras']}' ya existe.\n"
                        "Genere un nuevo código o use uno diferente.",
                        parent=self
                    )
                else:
                    messagebox.showerror("Error", str(e), parent=self)

# ─── Ventana Alertas de Stock ─────────────────────────────────────────────────

class AlertasStockWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("⚠ Alertas de Bajo Stock")
        self.geometry("680x440")
        self.configure(bg=COLORS["bg_card"])
        self.grab_set()
        self._build()

    def _build(self):
        tk.Label(self, text="⚠ Productos con Bajo Stock", font=FONT_H1,
                 bg=COLORS["bg_card"], fg=COLORS["yellow"]).pack(pady=16, padx=20, anchor="w")

        cols = ("Código", "Categoría", "Marca", "Modelo", "Stock", "Mínimo", "Proveedor")
        tree = ttk.Treeview(self, columns=cols, show="headings", height=14)
        widths = [100, 200, 100, 100, 60, 60, 130]
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w)
        tree.tag_configure("sin", foreground=COLORS["accent_red"])
        tree.tag_configure("bajo", foreground=COLORS["yellow"])

        vsb = ttk.Scrollbar(self, orient="vertical", command=tree.yview)
        vsb.pack(side="right", fill="y", padx=(0, 12), pady=40)
        tree.pack(fill="both", expand=True, padx=20, pady=8)

        alertas = alertas_bajo_stock()
        for p in alertas:
            tag = "sin" if p["stock"] == 0 else "bajo"
            tree.insert("", "end", values=(
                p["codigo_barras"], p["categoria"],
                p["marca"] or "", p["modelo"] or "",
                p["stock"], p["stock_minimo"], p["proveedor"] or ""
            ), tags=(tag,))

        if not alertas:
            tk.Label(self, text="✅ Todos los productos tienen stock suficiente.",
                     font=FONT_BODY, bg=COLORS["bg_card"], fg=COLORS["accent_green"]).pack(pady=20)

        tk.Label(self, text=f"Total: {len(alertas)} producto(s) con alerta",
                 font=FONT_SMALL, bg=COLORS["bg_card"], fg=COLORS["text_muted"]).pack(pady=(0, 8))


# ─── Reporte de Inventario ────────────────────────────────────────────────────

class ReporteInventarioWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("📊 Reporte de Inventario")
        self.geometry("560x500")
        self.configure(bg=COLORS["bg_card"])
        self.grab_set()
        self._build()

    def _build(self):
        tk.Label(self, text="📊 Resumen de Inventario", font=FONT_H1,
                 bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(pady=16, padx=20, anchor="w")

        from modules.database import get_connection
        conn = get_connection()
        c = conn.cursor()

        c.execute("""
            SELECT categoria,
                   COUNT(*) as productos,
                   SUM(stock) as total_stock,
                   SUM(precio * stock) as valor_total,
                   AVG(precio) as precio_promedio
            FROM inventario
            GROUP BY categoria
            ORDER BY categoria
        """)
        rows = [dict(r) for r in c.fetchall()]
        conn.close()

        cols = ("Categoría", "Productos", "Stock Total", "Valor (S/)", "Precio Prom.")
        tree = ttk.Treeview(self, columns=cols, show="headings", height=14)
        widths = [210, 90, 90, 100, 100]
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w)
        tree.pack(fill="both", expand=True, padx=20, pady=8)

        total_valor = 0
        total_prods = 0
        for r in rows:
            tree.insert("", "end", values=(
                r["categoria"], r["productos"], r["total_stock"] or 0,
                f"S/ {r['valor_total']:.2f}" if r["valor_total"] else "S/ 0.00",
                f"S/ {r['precio_promedio']:.2f}" if r["precio_promedio"] else "S/ 0.00"
            ))
            total_valor += r["valor_total"] or 0
            total_prods += r["productos"]

        tk.Label(self,
                 text=f"Total: {total_prods} productos  |  Valor total inventario: S/ {total_valor:.2f}",
                 font=("Segoe UI", 11, "bold"),
                 bg=COLORS["bg_card"], fg=COLORS["accent_green"]).pack(pady=12)

        tk.Button(self, text="Cerrar", font=FONT_BODY,
                  bg=COLORS["bg_input"], fg=COLORS["text_secondary"],
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  command=self.destroy).pack(pady=8)
