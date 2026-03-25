# 👁 Óptica Pro — Sistema de Gestión para Ópticas

Aplicación de escritorio completa para gestión de ópticas, desarrollada en Python con Tkinter.  
**No requiere instalación de librerías externas** — solo Python estándar.

---

## 📁 Estructura del Proyecto

```
optica_app/
├── main.py                  ← Punto de entrada
├── requirements.txt
├── optica.spec              ← Para generar .exe con PyInstaller
├── modules/
│   ├── __init__.py
│   ├── app.py               ← App principal + Dashboard
│   ├── database.py          ← Base de datos SQLite (toda la lógica)
│   ├── pacientes_view.py    ← Módulo de Pacientes
│   ├── recetas_view.py      ← Módulo de Recetas Oftalmológicas
│   ├── ventas_view.py       ← Módulo de Ventas y Administración
│   └── inventario_view.py   ← Módulo de Inventario
├── data/
│   └── optica.db            ← Base de datos SQLite (se crea automáticamente)
└── assets/
    └── icon.ico             ← (Opcional) Ícono de la aplicación
```

---

## 🚀 Cómo Ejecutar

### Opción 1 — Directamente en Python

```bash
# Requisito: Python 3.8 o superior (tkinter viene incluido)
python main.py
```

### Opción 2 — Desde PyCharm

1. Abrir PyCharm → **File > Open** → seleccionar la carpeta `optica_app/`
2. Asegurarse de que el intérprete de Python está configurado
3. Clic derecho en `main.py` → **Run 'main'**

---

## 📦 Generar el Instalador (.exe para Windows)

### Paso 1 — Instalar PyInstaller

```bash
pip install pyinstaller
```

### Paso 2 — Generar el ejecutable (método simple)

```bash
cd optica_app
pyinstaller --onefile --windowed --name "OpticaPro" main.py
```

### Paso 3 — Usando el archivo .spec (recomendado)

```bash
cd optica_app
pyinstaller optica.spec
```

El ejecutable se genera en: `dist/OpticaPro.exe`

### Paso 4 — Crear instalador con Inno Setup (opcional)

1. Descargar **Inno Setup** desde https://jrsoftware.org/isinfo.php
2. Crear un script .iss apuntando a `dist/OpticaPro.exe`
3. Compilar para obtener un instalador `Setup_OpticaPro.exe`

---

## 🗄 Base de Datos

- Tecnología: **SQLite** (archivo local, sin servidor)
- Ubicación: `data/optica.db`
- Se crea automáticamente al iniciar la aplicación
- Para hacer respaldo: simplemente copiar `optica.db`

### Tablas

| Tabla       | Descripción                              |
|-------------|------------------------------------------|
| `pacientes` | Registro de pacientes                    |
| `recetas`   | Recetas oftalmológicas vinculadas        |
| `inventario`| Productos con stock y códigos de barras  |
| `ventas`    | Ventas con estado de entrega y pagos     |
| `abonos`    | Historial de pagos por venta             |

---

## 📋 Módulos del Sistema

### 1. Dashboard
- KPIs en tiempo real (pacientes, ventas del mes, saldos, alertas)
- Accesos rápidos a todos los módulos
- Panel de alertas de bajo stock

### 2. Pacientes
- Registro completo (nombre, edad, teléfono, dirección)
- Buscador en tiempo real
- Historial de recetas por paciente

### 3. Recetas Oftalmológicas
- OD y OI: Esfera, Cilindro, Eje, DIP
- Tipo de visión (Lejos, Cerca, Bifocal, Progresivo...)
- Material de luna, Adición, Médico
- Observaciones médicas
- Vinculación directa con paciente

### 4. Ventas y Administración
- Selección de paciente + receta
- Búsqueda de montura desde inventario
- Cálculo automático: montura + lunas + biselado
- Control de abonos y saldo pendiente
- Estados: Pendiente / En proceso / Entregado
- Número de registro único automático

### 5. Inventario
- 10 categorías de productos
- Código de barras único generado automáticamente
- Buscador avanzado (categoría, marca, precio, código)
- Actualización automática de stock al registrar venta
- Alertas de bajo stock (colores en tabla)
- Reporte de valor de inventario por categoría

---

## 🎨 Características Técnicas

- **Interfaz**: Tkinter (incluido en Python, sin instalación extra)
- **Tema**: Oscuro profesional con paleta azul/cian
- **Base de datos**: SQLite con foreign keys
- **Arquitectura**: MVC simple (módulos separados)
- **Compatible**: Windows, macOS, Linux

---

## 🔧 Personalización

Para cambiar colores, editar el diccionario `COLORS` en cada archivo de módulo.

Para agregar categorías de inventario, editar la lista `CATEGORIAS` en `database.py`.

---

## 📄 Licencia

Proyecto de uso privado para gestión de óptica.
