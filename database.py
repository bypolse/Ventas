import sqlite3
import os

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ventas.db")

def obtener_conexion():
    """Retorna una conexión a la base de datos SQLite."""
    return sqlite3.connect(DB_NAME)

def inicializar_db():
    """Crea las tablas de ventas y productos si no existen."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    
    # Tabla de ventas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            monto REAL NOT NULL,
            ganancia REAL NOT NULL,
            descripcion TEXT
        )
    """)
    
    # Tabla de productos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL,
            costo REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            imagen_path TEXT
        )
    """)
    
    conn.commit()
    conn.close()

def registrar_venta(fecha, monto, ganancia, descripcion=""):
    """Inserta un nuevo registro de venta en la base de datos."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ventas (fecha, monto, ganancia, descripcion)
        VALUES (?, ?, ?, ?)
    """, (fecha, monto, ganancia, descripcion))
    conn.commit()
    conn.close()

def obtener_ventas_del_mes(mes, anio):
    """
    Retorna una lista de ventas para el mes y año dados.
    'mes' debe estar en formato 'MM' (ej. '07') y 'anio' en 'YYYY' (ej. '2026').
    """
    conn = obtener_conexion()
    cursor = conn.cursor()
    patron_fecha = f"{anio}-{mes}-%"
    cursor.execute("""
        SELECT id, fecha, monto, ganancia, descripcion 
        FROM ventas 
        WHERE fecha LIKE ?
        ORDER BY fecha DESC, id DESC
    """, (patron_fecha,))
    ventas = cursor.fetchall()
    conn.close()
    return ventas

def obtener_resumen_mensual(mes, anio):
    """
    Retorna el total de ventas (conteo), monto total y ganancia total de un mes específico.
    """
    conn = obtener_conexion()
    cursor = conn.cursor()
    patron_fecha = f"{anio}-{mes}-%"
    cursor.execute("""
        SELECT COUNT(id), SUM(monto), SUM(ganancia)
        FROM ventas
        WHERE fecha LIKE ?
    """, (patron_fecha,))
    resultado = cursor.fetchone()
    conn.close()
    
    cantidad = resultado[0] if resultado[0] is not None else 0
    monto_total = resultado[1] if resultado[1] is not None else 0.0
    ganancia_total = resultado[2] if resultado[2] is not None else 0.0
    
    return cantidad, monto_total, ganancia_total

def eliminar_venta(id_venta):
    """Elimina un registro de venta según su ID."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ventas WHERE id = ?", (id_venta,))
    conn.commit()
    conn.close()

# --- OPERACIONES DE PRODUCTOS ---

def registrar_producto(nombre, precio, costo, stock, imagen_path=""):
    """Inserta un nuevo producto en la base de datos."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO productos (nombre, precio, costo, stock, imagen_path)
        VALUES (?, ?, ?, ?, ?)
    """, (nombre, precio, costo, stock, imagen_path))
    conn.commit()
    conn.close()

def obtener_productos():
    """Retorna una lista con todos los productos registrados."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, nombre, precio, costo, stock, imagen_path 
        FROM productos
        ORDER BY nombre ASC
    """)
    productos = cursor.fetchall()
    conn.close()
    return productos

def obtener_producto_por_id(id_producto):
    """Retorna los detalles de un producto por su ID."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, nombre, precio, costo, stock, imagen_path 
        FROM productos 
        WHERE id = ?
    """, (id_producto,))
    producto = cursor.fetchone()
    conn.close()
    return producto

def actualizar_stock(id_producto, nuevo_stock):
    """Actualiza la cantidad en stock de un producto específico."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE productos 
        SET stock = ? 
        WHERE id = ?
    """, (nuevo_stock, id_producto))
    conn.commit()
    conn.close()

def eliminar_producto(id_producto):
    """Elimina un producto por su ID."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM productos WHERE id = ?", (id_producto,))
    conn.commit()
    conn.close()

def actualizar_producto(id_producto, nombre, precio, costo, stock, imagen_path):
    """Actualiza todos los detalles de un producto específico."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE productos 
        SET nombre = ?, precio = ?, costo = ?, stock = ?, imagen_path = ?
        WHERE id = ?
    """, (nombre, precio, costo, stock, imagen_path, id_producto))
    conn.commit()
    conn.close()

def obtener_ventas_del_dia(fecha):
    """Retorna una lista de ventas para una fecha específica 'YYYY-MM-DD'."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, fecha, monto, ganancia, descripcion 
        FROM ventas 
        WHERE fecha = ?
        ORDER BY id DESC
    """, (fecha,))
    ventas = cursor.fetchall()
    conn.close()
    return ventas

