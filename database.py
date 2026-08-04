import sqlite3
import os
import sys
import hashlib

def get_app_dir():
    """Retorna la ruta del directorio base de la aplicación (funciona en script y ejecutable PyInstaller)."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

DB_NAME = os.path.join(get_app_dir(), "ventas.db")

def obtener_conexion():
    """Retorna una conexión a la base de datos SQLite."""
    return sqlite3.connect(DB_NAME)

def inicializar_db():
    """Crea las tablas de ventas, productos y usuarios si no existen."""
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
    
    # Tabla de usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            contrasena TEXT NOT NULL,
            correo TEXT,
            foto_path TEXT
        )
    """)

    # Tabla de pagos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pagos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            fecha TEXT NOT NULL,
            monto REAL NOT NULL DEFAULT 0.0,
            detalles TEXT
        )
    """)
    
    # Migración automática si las columnas no existen
    cursor.execute("PRAGMA table_info(usuarios)")
    columnas = [info[1] for info in cursor.fetchall()]
    if "correo" not in columnas:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN correo TEXT")
    if "foto_path" not in columnas:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN foto_path TEXT")
    if "rol" not in columnas:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN rol TEXT DEFAULT 'Empleado'")
    if "fecha_registro" not in columnas:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN fecha_registro TEXT")
        cursor.execute("UPDATE usuarios SET fecha_registro = '2026-07-29 12:00:00' WHERE fecha_registro IS NULL")
    if "ultima_conexion" not in columnas:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN ultima_conexion TEXT")
        cursor.execute("UPDATE usuarios SET ultima_conexion = '2026-07-29 12:00:00' WHERE ultima_conexion IS NULL")
    
    # Sembrar el primer usuario si no existe
    cursor.execute("SELECT id FROM usuarios WHERE usuario = ?", ("JuanP",))
    row = cursor.fetchone()
    if row is None:
        hashed_pw = hashlib.sha256("30759832".encode('utf-8')).hexdigest()
        cursor.execute("INSERT INTO usuarios (usuario, contrasena, rol, fecha_registro, ultima_conexion) VALUES (?, ?, ?, ?, ?)", ("JuanP", hashed_pw, "Creador", "2026-07-29 12:00:00", "2026-07-29 12:00:00"))
    else:
        cursor.execute("UPDATE usuarios SET rol = 'Creador', fecha_registro = COALESCE(fecha_registro, '2026-07-29 12:00:00'), ultima_conexion = COALESCE(ultima_conexion, '2026-07-29 12:00:00') WHERE usuario = ?", ("JuanP",))

    # Asegurarnos de que el usuario 'juanp' (minúscula) también sea Creador si existe
    cursor.execute("UPDATE usuarios SET rol = 'Creador', fecha_registro = COALESCE(fecha_registro, '2026-07-29 12:00:00'), ultima_conexion = COALESCE(ultima_conexion, '2026-07-29 12:00:00') WHERE usuario = ?", ("juanp",))

    # Sembrar el usuario harl si no existe
    cursor.execute("SELECT id FROM usuarios WHERE usuario = ?", ("harl",))
    row_harl = cursor.fetchone()
    if row_harl is None:
        hashed_pw = hashlib.sha256("30759832".encode('utf-8')).hexdigest()
        cursor.execute("INSERT INTO usuarios (usuario, contrasena, rol, fecha_registro, ultima_conexion) VALUES (?, ?, ?, ?, ?)", ("harl", hashed_pw, "Creador", "2026-07-29 12:00:00", "2026-07-29 12:00:00"))
    else:
        cursor.execute("UPDATE usuarios SET rol = 'Creador', fecha_registro = COALESCE(fecha_registro, '2026-07-29 12:00:00'), ultima_conexion = COALESCE(ultima_conexion, '2026-07-29 12:00:00') WHERE usuario = ?", ("harl",))
    
    conn.commit()
    conn.close()

def registrar_usuario(usuario, contrasena, correo=None, foto_path=None, rol="Empleado"):
    """
    Registra un nuevo usuario con la contraseña hasheada, y de forma opcional su correo, foto_path y rol.
    Retorna True si tiene éxito, False si el usuario ya existe.
    """
    import datetime
    conn = obtener_conexion()
    cursor = conn.cursor()
    hashed_pw = hashlib.sha256(contrasena.encode('utf-8')).hexdigest()
    fecha_act = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cursor.execute("""
            INSERT INTO usuarios (usuario, contrasena, correo, foto_path, rol, fecha_registro, ultima_conexion) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (usuario, hashed_pw, correo, foto_path, rol, fecha_act, fecha_act))
        conn.commit()
        exito = True
    except sqlite3.IntegrityError:
        exito = False
    conn.close()
    return exito

def verificar_credenciales(usuario, contrasena):
    """
    Verifica si las credenciales coinciden con algún usuario de la base de datos.
    """
    conn = obtener_conexion()
    cursor = conn.cursor()
    hashed_pw = hashlib.sha256(contrasena.encode('utf-8')).hexdigest()
    cursor.execute("SELECT id FROM usuarios WHERE usuario = ? AND contrasena = ?", (usuario, hashed_pw))
    resultado = cursor.fetchone()
    conn.close()
    return resultado is not None

def obtener_usuario(usuario):
    """Retorna los datos de un usuario por su nombre."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("SELECT id, usuario, contrasena, correo, foto_path, rol, fecha_registro, ultima_conexion FROM usuarios WHERE usuario = ?", (usuario,))
    res = cursor.fetchone()
    conn.close()
    return res

def obtener_todos_los_usuarios():
    """Retorna una lista con todos los usuarios registrados ordenados por su última conexión (descendente)."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("SELECT id, usuario, contrasena, correo, foto_path, rol, fecha_registro, ultima_conexion FROM usuarios ORDER BY ultima_conexion DESC")
    res = cursor.fetchall()
    conn.close()
    return res

def actualizar_ultima_conexion(usuario):
    """Actualiza la fecha y hora de última conexión del usuario al momento actual."""
    import datetime
    conn = obtener_conexion()
    cursor = conn.cursor()
    fecha_act = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("UPDATE usuarios SET ultima_conexion = ? WHERE usuario = ?", (fecha_act, usuario))
    conn.commit()
    conn.close()

def eliminar_usuario(id_usuario):
    """Elimina un usuario por su ID."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usuarios WHERE id = ?", (id_usuario,))
    conn.commit()
    conn.close()
    return True

def actualizar_usuario(id_usuario, nuevo_usuario, nueva_contrasena, correo, foto_path):
    """Actualiza los datos del usuario. Si nueva_contrasena no es None ni vacía, la hashea y la actualiza."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    try:
        if nueva_contrasena:
            hashed_pw = hashlib.sha256(nueva_contrasena.encode('utf-8')).hexdigest()
            cursor.execute("""
                UPDATE usuarios 
                SET usuario = ?, contrasena = ?, correo = ?, foto_path = ? 
                WHERE id = ?
            """, (nuevo_usuario, hashed_pw, correo, foto_path, id_usuario))
        else:
            cursor.execute("""
                UPDATE usuarios 
                SET usuario = ?, correo = ?, foto_path = ? 
                WHERE id = ?
            """, (nuevo_usuario, correo, foto_path, id_usuario))
        conn.commit()
        exito = True
    except sqlite3.IntegrityError:
        exito = False
    conn.close()
    return exito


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


def obtener_top_ventas():
    """
    Retorna una lista de tuplas (producto, cantidad_vendida, total_recaudado, ganancia_total, imagen_path)
    ordenada de mayor a menor cantidad vendida.
    """
    conn = obtener_conexion()
    cursor = conn.cursor()
    
    # Obtener el mapa de nombre de producto a su imagen_path
    cursor.execute("SELECT nombre, imagen_path FROM productos")
    prod_images = {row[0]: row[1] for row in cursor.fetchall()}
    
    cursor.execute("SELECT descripcion, monto, ganancia FROM ventas")
    ventas = cursor.fetchall()
    conn.close()
    
    conteo = {}
    for descripcion, monto, ganancia in ventas:
        if not descripcion:
            continue
        # Limpiar prefijo
        nombre = None
        if descripcion.startswith("Venta: "):
            nombre = descripcion[len("Venta: "):]
        elif descripcion.startswith("Sale: "):
            nombre = descripcion[len("Sale: "):]
            
        if nombre:
            nombre = nombre.strip()
            if nombre not in conteo:
                conteo[nombre] = {"cantidad": 0, "monto": 0.0, "ganancia": 0.0}
            conteo[nombre]["cantidad"] += 1
            conteo[nombre]["monto"] += monto if monto is not None else 0.0
            conteo[nombre]["ganancia"] += ganancia if ganancia is not None else 0.0
            
    # Convertir a lista y ordenar por cantidad desc, luego por monto desc
    resultado = [
        (nombre, datos["cantidad"], datos["monto"], datos["ganancia"], prod_images.get(nombre, ""))
        for nombre, datos in conteo.items()
    ]
    resultado.sort(key=lambda x: (x[1], x[2]), reverse=True)
    return resultado


def registrar_pago(titulo, fecha, monto, detalles):
    """Inserta un nuevo registro de pago en la base de datos y retorna su id."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO pagos (titulo, fecha, monto, detalles)
        VALUES (?, ?, ?, ?)
    """, (titulo, fecha, monto, detalles))
    last_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return last_id


def actualizar_pago(id_pago, titulo, fecha, monto, detalles):
    """Actualiza un registro de pago según su ID."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE pagos 
        SET titulo = ?, fecha = ?, monto = ?, detalles = ?
        WHERE id = ?
    """, (titulo, fecha, monto, detalles, id_pago))
    conn.commit()
    conn.close()
    return True


def eliminar_pago(id_pago):
    """Elimina un registro de pago según su ID."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM pagos WHERE id = ?", (id_pago,))
    conn.commit()
    conn.close()
    return True


def obtener_pagos():
    """Retorna una lista con todos los pagos registrados ordenada por id descendente."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("SELECT id, titulo, fecha, monto, detalles FROM pagos ORDER BY id DESC")
    pagos = cursor.fetchall()
    conn.close()
    return pagos


def obtener_pago_por_id(id_pago):
    """Retorna un pago específico según su ID."""
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("SELECT id, titulo, fecha, monto, detalles FROM pagos WHERE id = ?", (id_pago,))
    pago = cursor.fetchone()
    conn.close()
    return pago


