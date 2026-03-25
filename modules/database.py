"""
Módulo de base de datos - SQLite
"""

import sqlite3
import os
from datetime import datetime

"""DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "optica.db")"""
"""DB_PATH = os.path.normpath(DB_PATH)"""


def get_db_path():
    
    app_data_path = os.path.join(os.environ['APPDATA'], 'OpticaPro')

    if not os.path.exists(app_data_path):
        os.makedirs(app_data_path, exist_ok=True)

    return os.path.join(app_data_path, 'optica.db')


DB_PATH = get_db_path()

def validar_fecha(fecha_str):
    """Valida que la fecha tenga formato YYYY-MM-DD."""
    try:
        from datetime import datetime
        datetime.strptime(fecha_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database():
    """Inicializa todas las tablas de la base de datos."""
    conn = get_connection()
    c = conn.cursor()

    # Tabla de pacientes
    c.execute("""
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            edad INTEGER,
            telefono TEXT,
            direccion TEXT,
            fecha_registro TEXT DEFAULT (date('now')),
            observaciones TEXT
        )
    """)

    # Tabla de recetas
    c.execute("""
        CREATE TABLE IF NOT EXISTS recetas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER NOT NULL,
            fecha TEXT DEFAULT (date('now')),
            -- Ojo derecho
            od_esfera REAL,
            od_cilindro REAL,
            od_eje INTEGER,
            od_dip REAL,
            -- Ojo izquierdo
            oi_esfera REAL,
            oi_cilindro REAL,
            oi_eje INTEGER,
            oi_dip REAL,
            -- General
            tipo_vision TEXT,
            material_luna TEXT,
            adicion REAL,
            costo_lunas REAL DEFAULT 0,
            precio_lunas REAL DEFAULT 0,
            observaciones TEXT,
            medico TEXT,
            FOREIGN KEY (paciente_id) REFERENCES pacientes(id)
        )
    """)

    # Tabla de inventario
    c.execute("""
        CREATE TABLE IF NOT EXISTS inventario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_barras TEXT UNIQUE NOT NULL,
            categoria TEXT NOT NULL,
            marca TEXT,
            modelo TEXT,
            color TEXT,
            costo_adquirido REAL DEFAULT 0,
            precio REAL NOT NULL,
            stock INTEGER DEFAULT 0,
            stock_minimo INTEGER DEFAULT 3,
            proveedor TEXT,
            fecha_ingreso TEXT DEFAULT (date('now')),
            descripcion TEXT
        )
    """)

    # Tabla de ventas
    c.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_registro TEXT UNIQUE,
            paciente_id INTEGER NOT NULL,
            receta_id INTEGER,
            fecha TEXT DEFAULT (date('now')),
            -- Productos
            montura_id INTEGER,
            montura_descripcion TEXT,
            montura_precio REAL DEFAULT 0,
            lunas_descripcion TEXT,
            lunas_precio REAL DEFAULT 0,
            medicion_biselado REAL DEFAULT 0,
            -- Financiero
            total REAL DEFAULT 0,
            abono REAL DEFAULT 0,
            saldo REAL DEFAULT 0,
            -- Estado
            estado_entrega TEXT DEFAULT 'Pendiente',
            fecha_entrega TEXT,
            observaciones TEXT,
            FOREIGN KEY (paciente_id) REFERENCES pacientes(id),
            FOREIGN KEY (receta_id) REFERENCES recetas(id),
            FOREIGN KEY (montura_id) REFERENCES inventario(id)
        )
    """)

    # Tabla de abonos
    c.execute("""
        CREATE TABLE IF NOT EXISTS abonos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venta_id INTEGER NOT NULL,
            fecha TEXT DEFAULT (date('now')),
            monto REAL NOT NULL,
            observacion TEXT,
            FOREIGN KEY (venta_id) REFERENCES ventas(id)
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Base de datos inicializada correctamente.")


# ─── PACIENTES ─────────────────────────────────────────────────────────────────

def crear_paciente(nombre, edad, telefono, direccion="", observaciones=""):
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute("""
            INSERT INTO pacientes (nombre, edad, telefono, direccion, observaciones)
            VALUES (?, ?, ?, ?, ?)
        """, (nombre, edad, telefono, direccion, observaciones))
        pid = c.lastrowid
        conn.commit()
        return pid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def obtener_pacientes(busqueda=""):
    conn = get_connection()
    c = conn.cursor()
    if busqueda:
        c.execute("""
            SELECT * FROM pacientes
            WHERE nombre LIKE ? OR telefono LIKE ?
            ORDER BY nombre
        """, (f"%{busqueda}%", f"%{busqueda}%"))
    else:
        c.execute("SELECT * FROM pacientes ORDER BY nombre")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def obtener_paciente(pid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM pacientes WHERE id = ?", (pid,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def actualizar_paciente(pid, nombre, edad, telefono, direccion="", observaciones=""):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        UPDATE pacientes SET nombre=?, edad=?, telefono=?, direccion=?, observaciones=?
        WHERE id=?
    """, (nombre, edad, telefono, direccion, observaciones, pid))
    conn.commit()
    conn.close()


def eliminar_paciente(pid):
    conn = get_connection()
    try:
        c = conn.cursor()
        # Verificar si tiene ventas o recetas asociadas
        c.execute("SELECT COUNT(*) as n FROM recetas WHERE paciente_id=?", (pid,))
        if c.fetchone()["n"] > 0:
            raise Exception("El paciente tiene recetas asociadas. Elimine primero las recetas.")
        c.execute("SELECT COUNT(*) as n FROM ventas WHERE paciente_id=?", (pid,))
        if c.fetchone()["n"] > 0:
            raise Exception("El paciente tiene ventas asociadas. No se puede eliminar.")
        c.execute("DELETE FROM pacientes WHERE id=?", (pid,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ─── RECETAS ──────────────────────────────────────────────────────────────────


def crear_receta(paciente_id, datos):
        conn = get_connection()
        c = conn.cursor()
        c.execute("""
            INSERT INTO recetas (paciente_id, fecha,
                od_esfera, od_cilindro, od_eje, od_dip,
                oi_esfera, oi_cilindro, oi_eje, oi_dip,
                tipo_vision, material_luna,costo_lunas, precio_lunas, adicion, observaciones, medico)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            paciente_id,
            datos.get("fecha", datetime.now().strftime("%Y-%m-%d")),
            datos.get("od_esfera"), datos.get("od_cilindro"),
            datos.get("od_eje"), datos.get("od_dip"),
            datos.get("oi_esfera"), datos.get("oi_cilindro"),
            datos.get("oi_eje"), datos.get("oi_dip"),
            datos.get("tipo_vision"), datos.get("material_luna"),
            datos.get("costo_lunas", 0),
            datos.get("precio_lunas", 0),
            datos.get("adicion"), datos.get("observaciones"),
            datos.get("medico")
        ))

        rid = c.lastrowid
        conn.commit()
        conn.close()
        return rid


def obtener_recetas_paciente(paciente_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM recetas WHERE paciente_id=? ORDER BY fecha DESC", (paciente_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def obtener_receta(rid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM recetas WHERE id=?", (rid,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def eliminar_receta(rid):
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) as n FROM ventas WHERE receta_id=?", (rid,))
        n = c.fetchone()["n"]
        if n > 0:
            raise Exception(f"VENTAS_ASOCIADAS:{n}")
        c.execute("DELETE FROM recetas WHERE id=?", (rid,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def desvincular_receta_ventas(rid):
    """Desvincula la receta de todas sus ventas y luego la elimina."""
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute("UPDATE ventas SET receta_id=NULL WHERE receta_id=?", (rid,))
        c.execute("DELETE FROM recetas WHERE id=?", (rid,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def actualizar_receta(rid, datos):
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute("""
            UPDATE recetas SET
                fecha=?, od_esfera=?, od_cilindro=?, od_eje=?, od_dip=?,
                oi_esfera=?, oi_cilindro=?, oi_eje=?, oi_dip=?,
                tipo_vision=?, material_luna=?, precio_lunas=?, costo_lunas=?,
                adicion=?, observaciones=?, medico=?
            WHERE id=?
        """, (
            datos.get("fecha"), datos.get("od_esfera"), datos.get("od_cilindro"),
            datos.get("od_eje"), datos.get("od_dip"),
            datos.get("oi_esfera"), datos.get("oi_cilindro"),
            datos.get("oi_eje"), datos.get("oi_dip"),
            datos.get("tipo_vision"), datos.get("material_luna"),
            datos.get("precio_lunas", 0), datos.get("costo_lunas", 0),
            datos.get("adicion"), datos.get("observaciones"),
            datos.get("medico"), rid
        ))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ─── INVENTARIO ───────────────────────────────────────────────────────────────

CATEGORIAS = [
    "Monturas Acetato Hombre",
    "Monturas Acetato Mujer",
    "Monturas Tendencia Hombre",
    "Monturas Tendencia Mujer",
    "Lentes de Sol UV",
    "Lentes de Sol Polarizados",
    "Monturas Niños",
    "Monturas Niñas",
    "Monturas Simples",
    "Monturas de Marca",
]


def generar_codigo_barras():
    import random
    conn = get_connection()
    c = conn.cursor()
    while True:
        codigo = f"OPT{random.randint(100000, 999999)}"
        c.execute("SELECT id FROM inventario WHERE codigo_barras=?", (codigo,))
        if not c.fetchone():
            conn.close()
            return codigo


def crear_producto(datos):
    conn = get_connection()
    c = conn.cursor()
    codigo = datos.get("codigo_barras") or generar_codigo_barras()
    c.execute("""
        INSERT INTO inventario (codigo_barras, categoria, marca, modelo, color,
            precio, costo_adquirido, stock, stock_minimo, proveedor, descripcion)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
    """, (
        codigo,
        datos["categoria"], datos.get("marca", ""),
        datos.get("modelo", ""), datos.get("color", ""),
        datos["precio"], datos.get("costo_adquirido", 0),
        datos.get("stock", 0),
        datos.get("stock_minimo", 3),
        datos.get("proveedor", ""), datos.get("descripcion", "")
    ))
    pid = c.lastrowid
    conn.commit()
    conn.close()
    return pid, codigo


def obtener_productos(busqueda="", categoria=""):
    conn = get_connection()
    c = conn.cursor()
    query = "SELECT * FROM inventario WHERE 1=1"
    params = []
    if busqueda:
        query += " AND (marca LIKE ? OR modelo LIKE ? OR codigo_barras LIKE ? OR color LIKE ?)"
        params += [f"%{busqueda}%"] * 4
    if categoria:
        query += " AND categoria=?"
        params.append(categoria)
    query += " ORDER BY categoria, marca, modelo"
    c.execute(query, params)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def obtener_producto(pid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM inventario WHERE id=?", (pid,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def actualizar_producto(pid, datos):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        UPDATE inventario SET categoria=?, marca=?, modelo=?, color=?,
            precio=?, costo_adquirido=?, stock=?, stock_minimo=?, proveedor=?, descripcion=?
        WHERE id=?
    """, (
        datos["categoria"], datos.get("marca", ""),
        datos.get("modelo", ""), datos.get("color", ""),
        datos["precio"],datos.get("costo_adquirido", 0),
        datos.get("stock", 0),
        datos.get("stock_minimo", 3),
        datos.get("proveedor", ""), datos.get("descripcion", ""),
        pid
    ))
    conn.commit()
    conn.close()


def eliminar_producto(pid):
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) as n FROM ventas WHERE montura_id=?", (pid,))
        if c.fetchone()["n"] > 0:
            raise Exception("Este producto tiene ventas asociadas. No se puede eliminar.")
        c.execute("DELETE FROM inventario WHERE id=?", (pid,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def descontar_stock(producto_id, cantidad=1):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE inventario SET stock = stock - ? WHERE id=? AND stock >= ?",
              (cantidad, producto_id, cantidad))
    affected = c.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def alertas_bajo_stock():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM inventario WHERE stock <= stock_minimo ORDER BY stock")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


# ─── VENTAS ───────────────────────────────────────────────────────────────────

def generar_numero_registro():
    conn = get_connection()
    c = conn.cursor()
    hoy = datetime.now().strftime("%Y%m%d")
    c.execute("SELECT COUNT(*) as n FROM ventas WHERE fecha LIKE ?", (datetime.now().strftime("%Y-%m-%d"),))
    n = c.fetchone()["n"] + 1
    conn.close()
    return f"VTA-{hoy}-{n:04d}"


def crear_venta(datos):
    conn = get_connection()
    c = conn.cursor()
    numero = generar_numero_registro()
    total = datos.get("total", 0)
    abono = datos.get("abono", 0)
    saldo = total - abono
    c.execute("""
        INSERT INTO ventas (numero_registro, paciente_id, receta_id, fecha,
            montura_id, montura_descripcion, montura_precio,
            lunas_descripcion, lunas_precio, medicion_biselado,
            total, abono, saldo, estado_entrega, observaciones)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        numero,
        datos["paciente_id"], datos.get("receta_id"),
        datos.get("fecha", datetime.now().strftime("%Y-%m-%d")),
        datos.get("montura_id"), datos.get("montura_descripcion", ""),
        datos.get("montura_precio", 0),
        datos.get("lunas_descripcion", ""), datos.get("lunas_precio", 0),
        datos.get("medicion_biselado", 0),
        total, abono, saldo,
        datos.get("estado_entrega", "Pendiente"),
        datos.get("observaciones", "")
    ))
    vid = c.lastrowid
    conn.commit()

    # Descontar stock si hay montura
    if datos.get("montura_id"):
        conn2 = get_connection()
        conn2.execute("UPDATE inventario SET stock = stock - 1 WHERE id=? AND stock > 0",
                      (datos["montura_id"],))
        conn2.commit()
        conn2.close()

    conn.close()
    return vid, numero


def obtener_ventas(busqueda="", estado=""):
    conn = get_connection()
    c = conn.cursor()
    query = """
        SELECT v.*, p.nombre as paciente_nombre, p.telefono as paciente_telefono
        FROM ventas v
        LEFT JOIN pacientes p ON v.paciente_id = p.id
        WHERE 1=1
    """
    params = []
    if busqueda:
        query += " AND (p.nombre LIKE ? OR v.numero_registro LIKE ?)"
        params += [f"%{busqueda}%"] * 2
    if estado:
        query += " AND v.estado_entrega=?"
        params.append(estado)
    query += " ORDER BY v.fecha DESC, v.id DESC"
    c.execute(query, params)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def obtener_venta(vid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT v.*, p.nombre as paciente_nombre
        FROM ventas v
        LEFT JOIN pacientes p ON v.paciente_id = p.id
        WHERE v.id=?
    """, (vid,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def actualizar_estado_entrega(vid, estado):
    conn = get_connection()
    try:
        c = conn.cursor()
        fecha = datetime.now().strftime("%Y-%m-%d") if estado in ("Entregado", "Cancelado") else None
        c.execute("UPDATE ventas SET estado_entrega=?, fecha_entrega=? WHERE id=?",
                  (estado, fecha, vid))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def registrar_abono(venta_id, monto, observacion=""):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO abonos (venta_id, monto, observacion) VALUES (?,?,?)",
              (venta_id, monto, observacion))
    c.execute("UPDATE ventas SET abono = abono + ?, saldo = saldo - ? WHERE id=?",
              (monto, monto, venta_id))
    conn.commit()
    conn.close()

def actualizar_venta(vid, datos):
    conn = get_connection()
    c = conn.cursor()
    total = datos.get("total", 0)
    abono_actual = datos.get("abono_actual", 0)
    saldo = max(total - abono_actual, 0)
    c.execute("""
        UPDATE ventas SET
            receta_id = ?,
            fecha = ?,
            montura_id = ?,
            montura_descripcion = ?,
            montura_precio = ?,
            lunas_descripcion = ?,
            lunas_precio = ?,
            medicion_biselado = ?,
            total = ?,
            saldo = ?,
            observaciones = ?
        WHERE id = ?
    """, (
        datos.get("receta_id"),
        datos.get("fecha"),
        datos.get("montura_id"),
        datos.get("montura_descripcion", ""),
        datos.get("montura_precio", 0),
        datos.get("lunas_descripcion", ""),
        datos.get("lunas_precio", 0),
        datos.get("medicion_biselado", 0),
        total,
        saldo,
        datos.get("observaciones", ""),
        vid
    ))
    conn.commit()
    conn.close()


def obtener_abonos(venta_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM abonos WHERE venta_id=? ORDER BY fecha DESC", (venta_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


# ─── REPORTES ─────────────────────────────────────────────────────────────────

def reporte_ventas_periodo(fecha_inicio, fecha_fin):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT v.*, p.nombre as paciente_nombre
        FROM ventas v
        LEFT JOIN pacientes p ON v.paciente_id = p.id
        WHERE v.fecha BETWEEN ? AND ?
        ORDER BY v.fecha
    """, (fecha_inicio, fecha_fin))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def estadisticas_dashboard():
    conn = get_connection()
    c = conn.cursor()
    stats = {}

    c.execute("SELECT COUNT(*) as n FROM pacientes")
    stats["total_pacientes"] = c.fetchone()["n"]

    c.execute("SELECT COUNT(*) as n FROM ventas")
    stats["total_ventas"] = c.fetchone()["n"]

    c.execute("SELECT COUNT(*) as n FROM ventas WHERE estado_entrega='Pendiente'")
    stats["ventas_pendientes"] = c.fetchone()["n"]

    c.execute("SELECT SUM(abono) as s FROM ventas WHERE fecha LIKE ? AND estado_entrega != 'Cancelado'",
              (datetime.now().strftime("%Y-%m-%d"),))
    row = c.fetchone()
    stats["ventas_hoy"] = row["s"] or 0

    c.execute("SELECT SUM(saldo) as s FROM ventas WHERE saldo > 0")
    row = c.fetchone()
    stats["saldo_pendiente"] = row["s"] or 0

    c.execute("SELECT COUNT(*) as n FROM inventario WHERE stock <= stock_minimo")
    stats["alertas_stock"] = c.fetchone()["n"]

    c.execute(
        "SELECT SUM(abono) as s FROM ventas WHERE strftime('%Y-%m', fecha) = strftime('%Y-%m', 'now') AND estado_entrega != 'Cancelado'")
    row = c.fetchone()
    stats["ventas_mes"] = row["s"] or 0

    # Ganancias estimadas hoy = abonos hoy - costos de ventas de hoy
    c.execute("""
            SELECT
                COALESCE(SUM(v.abono), 0) as total_abonos,
                COALESCE(SUM(COALESCE(i.costo_adquirido, 0)), 0) as costo_monturas,
                COALESCE(SUM(COALESCE(r.costo_lunas, 0)), 0) as costo_lunas
            FROM ventas v
            LEFT JOIN inventario i ON v.montura_id = i.id
            LEFT JOIN recetas r ON v.receta_id = r.id
            WHERE v.fecha LIKE ? AND v.estado_entrega != 'Cancelado'
        """, (datetime.now().strftime("%Y-%m-%d"),))
    row = c.fetchone()
    ganancia = (row["total_abonos"] or 0) - (row["costo_monturas"] or 0) - (row["costo_lunas"] or 0)
    stats["ganancia_hoy"] = ganancia

    conn.close()
    return stats
