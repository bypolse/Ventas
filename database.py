import os
import sys
import hashlib
from supabase import create_client, Client

SUPABASE_URL = "https://ohkkiurmdwuhlmqlhfwn.supabase.co"
SUPABASE_KEY = "sb_publishable_auJt8IUCjGjTGAHZbNfd1g_S-s-4aG7"

# Instancia global del cliente de Supabase
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def get_app_dir():
    """Retorna la ruta del directorio base de la aplicación."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def inicializar_db():
    """Garantiza los usuarios creadores iniciales en Supabase si no existen."""
    try:
        # Verificar usuario JuanP
        res = supabase.table('usuarios').select('id').eq('usuario', 'JuanP').execute()
        if not res.data:
            hashed_pw = hashlib.sha256("30759832".encode('utf-8')).hexdigest()
            supabase.table('usuarios').insert({
                'usuario': 'JuanP',
                'contrasena': hashed_pw,
                'rol': 'Creador',
                'fecha_registro': '2026-07-29 12:00:00',
                'ultima_conexion': '2026-07-29 12:00:00'
            }).execute()

        # Verificar usuario harl
        res_harl = supabase.table('usuarios').select('id').eq('usuario', 'harl').execute()
        if not res_harl.data:
            hashed_pw = hashlib.sha256("30759832".encode('utf-8')).hexdigest()
            supabase.table('usuarios').insert({
                'usuario': 'harl',
                'contrasena': hashed_pw,
                'rol': 'Creador',
                'fecha_registro': '2026-07-29 12:00:00',
                'ultima_conexion': '2026-07-29 12:00:00'
            }).execute()
    except Exception as e:
        print(f"Error al inicializar usuarios en Supabase: {e}")

# --- OPERACIONES DE USUARIOS ---

def registrar_usuario(usuario, contrasena, correo=None, foto_path=None, rol="Empleado"):
    """Registra un nuevo usuario en Supabase."""
    import datetime
    hashed_pw = hashlib.sha256(contrasena.encode('utf-8')).hexdigest()
    fecha_act = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        supabase.table('usuarios').insert({
            'usuario': usuario,
            'contrasena': hashed_pw,
            'correo': correo,
            'foto_path': foto_path,
            'rol': rol,
            'fecha_registro': fecha_act,
            'ultima_conexion': fecha_act
        }).execute()
        return True
    except Exception as e:
        print(f"Error registrando usuario: {e}")
        return False

def verificar_credenciales(usuario, contrasena):
    """Verifica si las credenciales coinciden con algún usuario en Supabase."""
    hashed_pw = hashlib.sha256(contrasena.encode('utf-8')).hexdigest()
    try:
        res = supabase.table('usuarios').select('id').eq('usuario', usuario).eq('contrasena', hashed_pw).execute()
        return len(res.data) > 0
    except Exception as e:
        print(f"Error verificando credenciales: {e}")
        return False

def obtener_usuario(usuario):
    """Retorna los datos de un usuario por su nombre."""
    try:
        res = supabase.table('usuarios').select('id, usuario, contrasena, correo, foto_path, rol, fecha_registro, ultima_conexion').eq('usuario', usuario).execute()
        if res.data:
            u = res.data[0]
            return (u['id'], u['usuario'], u['contrasena'], u.get('correo'), u.get('foto_path'), u.get('rol', 'Empleado'), u.get('fecha_registro'), u.get('ultima_conexion'))
    except Exception as e:
        print(f"Error obteniendo usuario: {e}")
    return None

def obtener_todos_los_usuarios():
    """Retorna lista con todos los usuarios registrados."""
    try:
        res = supabase.table('usuarios').select('id, usuario, contrasena, correo, foto_path, rol, fecha_registro, ultima_conexion').order('ultima_conexion', desc=True).execute()
        return [
            (u['id'], u['usuario'], u['contrasena'], u.get('correo'), u.get('foto_path'), u.get('rol', 'Empleado'), u.get('fecha_registro'), u.get('ultima_conexion'))
            for u in res.data
        ]
    except Exception as e:
        print(f"Error obteniendo todos los usuarios: {e}")
        return []

def actualizar_ultima_conexion(usuario):
    """Actualiza la fecha y hora de última conexión del usuario."""
    import datetime
    fecha_act = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        supabase.table('usuarios').update({'ultima_conexion': fecha_act}).eq('usuario', usuario).execute()
    except Exception as e:
        print(f"Error actualizando última conexión: {e}")

def eliminar_usuario(id_usuario):
    """Elimina un usuario por su ID."""
    try:
        supabase.table('usuarios').delete().eq('id', id_usuario).execute()
        return True
    except Exception as e:
        print(f"Error eliminando usuario: {e}")
        return False

def actualizar_usuario(id_usuario, nuevo_usuario, nueva_contrasena, correo, foto_path):
    """Actualiza los datos del usuario."""
    try:
        data = {
            'usuario': nuevo_usuario,
            'correo': correo,
            'foto_path': foto_path
        }
        if nueva_contrasena:
            data['contrasena'] = hashlib.sha256(nueva_contrasena.encode('utf-8')).hexdigest()
        supabase.table('usuarios').update(data).eq('id', id_usuario).execute()
        return True
    except Exception as e:
        print(f"Error actualizando usuario: {e}")
        return False


# --- OPERACIONES DE VENTAS ---

def registrar_venta(fecha, monto, ganancia, descripcion=""):
    """Inserta un nuevo registro de venta en Supabase."""
    try:
        supabase.table('ventas').insert({
            'fecha': fecha,
            'monto': float(monto),
            'ganancia': float(ganancia),
            'descripcion': descripcion
        }).execute()
    except Exception as e:
        print(f"Error registrando venta: {e}")

def obtener_ventas_del_mes(mes, anio):
    """Retorna una lista de ventas para el mes y año dados ('MM', 'YYYY')."""
    try:
        patron = f"{anio}-{mes}-%"
        res = supabase.table('ventas').select('id, fecha, monto, ganancia, descripcion').like('fecha', patron).order('fecha', desc=True).order('id', desc=True).execute()
        return [
            (v['id'], v['fecha'], float(v['monto']), float(v['ganancia']), v.get('descripcion', ''))
            for v in res.data
        ]
    except Exception as e:
        print(f"Error obteniendo ventas del mes: {e}")
        return []

def obtener_resumen_mensual(mes, anio):
    """Retorna conteo, monto total y ganancia total de un mes específico."""
    ventas = obtener_ventas_del_mes(mes, anio)
    cantidad = len(ventas)
    monto_total = sum(v[2] for v in ventas) if cantidad > 0 else 0.0
    ganancia_total = sum(v[3] for v in ventas) if cantidad > 0 else 0.0
    return cantidad, monto_total, ganancia_total

def eliminar_venta(id_venta):
    """Elimina un registro de venta por su ID."""
    try:
        supabase.table('ventas').delete().eq('id', id_venta).execute()
    except Exception as e:
        print(f"Error eliminando venta: {e}")


# --- OPERACIONES DE PRODUCTOS ---

def registrar_producto(nombre, precio, costo, stock, imagen_path=""):
    """Inserta un nuevo producto en Supabase."""
    try:
        supabase.table('productos').insert({
            'nombre': nombre,
            'precio': float(precio),
            'costo': float(costo),
            'stock': int(stock),
            'imagen_path': imagen_path
        }).execute()
    except Exception as e:
        print(f"Error registrando producto: {e}")

def obtener_productos():
    """Retorna lista con todos los productos registrados."""
    try:
        res = supabase.table('productos').select('id, nombre, precio, costo, stock, imagen_path').order('nombre', desc=False).execute()
        return [
            (p['id'], p['nombre'], float(p['precio']), float(p['costo']), int(p['stock']), p.get('imagen_path', ''))
            for p in res.data
        ]
    except Exception as e:
        print(f"Error obteniendo productos: {e}")
        return []

def obtener_producto_por_id(id_producto):
    """Retorna los detalles de un producto por su ID."""
    try:
        res = supabase.table('productos').select('id, nombre, precio, costo, stock, imagen_path').eq('id', id_producto).execute()
        if res.data:
            p = res.data[0]
            return (p['id'], p['nombre'], float(p['precio']), float(p['costo']), int(p['stock']), p.get('imagen_path', ''))
    except Exception as e:
        print(f"Error obteniendo producto por ID: {e}")
    return None

def actualizar_stock(id_producto, nuevo_stock):
    """Actualiza la cantidad en stock de un producto específico."""
    try:
        supabase.table('productos').update({'stock': int(nuevo_stock)}).eq('id', id_producto).execute()
    except Exception as e:
        print(f"Error actualizando stock: {e}")

def eliminar_producto(id_producto):
    """Elimina un producto por su ID."""
    try:
        supabase.table('productos').delete().eq('id', id_producto).execute()
    except Exception as e:
        print(f"Error eliminando producto: {e}")

def actualizar_producto(id_producto, nombre, precio, costo, stock, imagen_path):
    """Actualiza todos los detalles de un producto."""
    try:
        supabase.table('productos').update({
            'nombre': nombre,
            'precio': float(precio),
            'costo': float(costo),
            'stock': int(stock),
            'imagen_path': imagen_path
        }).eq('id', id_producto).execute()
    except Exception as e:
        print(f"Error actualizando producto: {e}")

def obtener_ventas_del_dia(fecha):
    """Retorna una lista de ventas para una fecha específica 'YYYY-MM-DD'."""
    try:
        res = supabase.table('ventas').select('id, fecha, monto, ganancia, descripcion').eq('fecha', fecha).order('id', desc=True).execute()
        return [
            (v['id'], v['fecha'], float(v['monto']), float(v['ganancia']), v.get('descripcion', ''))
            for v in res.data
        ]
    except Exception as e:
        print(f"Error obteniendo ventas del día: {e}")
        return []

def obtener_top_ventas():
    """Retorna lista de tuplas (producto, cantidad_vendida, total_recaudado, ganancia_total, imagen_path)."""
    try:
        prods = supabase.table('productos').select('nombre, imagen_path').execute()
        prod_images = {p['nombre']: p.get('imagen_path', '') for p in prods.data}
        
        ventas_res = supabase.table('ventas').select('descripcion, monto, ganancia').execute()
        ventas = ventas_res.data if ventas_res.data else []
        
        conteo = {}
        for v in ventas:
            descripcion = v.get('descripcion', '')
            if not descripcion:
                continue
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
                conteo[nombre]["monto"] += float(v['monto']) if v.get('monto') is not None else 0.0
                conteo[nombre]["ganancia"] += float(v['ganancia']) if v.get('ganancia') is not None else 0.0
                
        resultado = [
            (nombre, datos["cantidad"], datos["monto"], datos["ganancia"], prod_images.get(nombre, ""))
            for nombre, datos in conteo.items()
        ]
        resultado.sort(key=lambda x: (x[1], x[2]), reverse=True)
        return resultado
    except Exception as e:
        print(f"Error obteniendo top ventas: {e}")
        return []


# --- OPERACIONES DE PAGOS ---

def registrar_pago(titulo, fecha, monto, detalles):
    """Inserta un nuevo registro de pago en Supabase y retorna su id."""
    try:
        res = supabase.table('pagos').insert({
            'titulo': titulo,
            'fecha': fecha,
            'monto': float(monto),
            'detalles': detalles
        }).execute()
        if res.data:
            return res.data[0]['id']
    except Exception as e:
        print(f"Error registrando pago: {e}")
    return None

def actualizar_pago(id_pago, titulo, fecha, monto, detalles):
    """Actualiza un registro de pago según su ID."""
    try:
        supabase.table('pagos').update({
            'titulo': titulo,
            'fecha': fecha,
            'monto': float(monto),
            'detalles': detalles
        }).eq('id', id_pago).execute()
        return True
    except Exception as e:
        print(f"Error actualizando pago: {e}")
        return False

def eliminar_pago(id_pago):
    """Elimina un registro de pago según su ID."""
    try:
        supabase.table('pagos').delete().eq('id', id_pago).execute()
        return True
    except Exception as e:
        print(f"Error eliminando pago: {e}")
        return False

def obtener_pagos():
    """Retorna una lista con todos los pagos registrados."""
    try:
        res = supabase.table('pagos').select('id, titulo, fecha, monto, detalles').order('id', desc=True).execute()
        return [
            (p['id'], p['titulo'], p['fecha'], float(p['monto']), p.get('detalles', ''))
            for p in res.data
        ]
    except Exception as e:
        print(f"Error obteniendo pagos: {e}")
        return []

def obtener_pago_por_id(id_pago):
    """Retorna un pago específico según su ID."""
    try:
        res = supabase.table('pagos').select('id, titulo, fecha, monto, detalles').eq('id', id_pago).execute()
        if res.data:
            p = res.data[0]
            return (p['id'], p['titulo'], p['fecha'], float(p['monto']), p.get('detalles', ''))
    except Exception as e:
        print(f"Error obteniendo pago por ID: {e}")
    return None



