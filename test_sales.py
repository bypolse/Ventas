import unittest
import os
import tempfile
import sqlite3
import json

# Modificar el entorno para usar una base de datos de prueba
import database

class TestDatabase(unittest.TestCase):
    def setUp(self):
        # Usar una base de datos temporal para pruebas
        self.db_fd, self.db_path = tempfile.mkstemp()
        database.DB_NAME = self.db_path
        database.inicializar_db()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(self.db_path)

    def test_inicializacion(self):
        # Verificar que ambas tablas existen
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='ventas'")
        table_ventas = cursor.fetchone()
        self.assertIsNotNone(table_ventas)
        self.assertEqual(table_ventas[0], "ventas")

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='productos'")
        table_productos = cursor.fetchone()
        self.assertIsNotNone(table_productos)
        self.assertEqual(table_productos[0], "productos")
        
        conn.close()

    def test_registrar_venta(self):
        database.registrar_venta("2026-07-30", 150.0, 45.0, "Venta de prueba 1")
        database.registrar_venta("2026-07-31", 200.0, 60.0, "Venta de prueba 2")
        
        ventas = database.obtener_ventas_del_mes("07", "2026")
        self.assertEqual(len(ventas), 2)
        self.assertEqual(ventas[0][1], "2026-07-31")

    def test_obtener_resumen_mensual(self):
        database.registrar_venta("2026-07-30", 150.0, 45.0, "Venta de prueba 1")
        database.registrar_venta("2026-07-31", 200.0, 60.0, "Venta de prueba 2")
        database.registrar_venta("2026-08-01", 300.0, 90.0, "Venta de agosto")

        cantidad, monto, ganancia = database.obtener_resumen_mensual("07", "2026")
        self.assertEqual(cantidad, 2)
        self.assertEqual(monto, 350.0)
        self.assertEqual(ganancia, 105.0)

    def test_eliminar_venta(self):
        database.registrar_venta("2026-07-30", 150.0, 45.0, "Venta a eliminar")
        ventas = database.obtener_ventas_del_mes("07", "2026")
        self.assertEqual(len(ventas), 1)
        
        id_venta = ventas[0][0]
        database.eliminar_venta(id_venta)
        
        ventas_despues = database.obtener_ventas_del_mes("07", "2026")
        self.assertEqual(len(ventas_despues), 0)

    # --- PRUEBAS DE PRODUCTOS E INVENTARIO ---

    def test_registrar_y_obtener_productos(self):
        database.registrar_producto("Camiseta", 25.0, 10.0, 50, "camiseta.png")
        database.registrar_producto("Pantalón", 45.0, 20.0, 30, "pantalon.png")

        productos = database.obtener_productos()
        self.assertEqual(len(productos), 2)
        self.assertEqual(productos[0][1], "Camiseta")  # Orden alfabético
        self.assertEqual(productos[0][2], 25.0)
        self.assertEqual(productos[0][3], 10.0)
        self.assertEqual(productos[0][4], 50)
        self.assertEqual(productos[0][5], "camiseta.png")

    def test_actualizar_stock(self):
        database.registrar_producto("Gorra", 15.0, 5.0, 10, "gorra.png")
        productos = database.obtener_productos()
        id_prod = productos[0][0]

        database.actualizar_stock(id_prod, 15)
        prod_actualizado = database.obtener_producto_por_id(id_prod)
        self.assertEqual(prod_actualizado[4], 15)

    def test_actualizar_producto(self):
        database.registrar_producto("Gorra", 15.0, 5.0, 10, "gorra.png")
        productos = database.obtener_productos()
        id_prod = productos[0][0]

        database.actualizar_producto(id_prod, "Super Gorra", 20.0, 8.0, 12, "super_gorra.png")
        prod_actualizado = database.obtener_producto_por_id(id_prod)
        self.assertEqual(prod_actualizado[1], "Super Gorra")
        self.assertEqual(prod_actualizado[2], 20.0)
        self.assertEqual(prod_actualizado[3], 8.0)
        self.assertEqual(prod_actualizado[4], 12)
        self.assertEqual(prod_actualizado[5], "super_gorra.png")

    def test_eliminar_producto(self):
        database.registrar_producto("Zapatos", 80.0, 40.0, 5, "")
        productos = database.obtener_productos()
        self.assertEqual(len(productos), 1)

        id_prod = productos[0][0]
        database.eliminar_producto(id_prod)
        
        productos_despues = database.obtener_productos()
        self.assertEqual(len(productos_despues), 0)

    def test_obtener_ventas_del_dia(self):
        database.registrar_venta("2026-07-30", 150.0, 45.0, "Venta del 30")
        database.registrar_venta("2026-07-31", 200.0, 60.0, "Venta del 31")

        ventas = database.obtener_ventas_del_dia("2026-07-30")
        self.assertEqual(len(ventas), 1)
        self.assertEqual(ventas[0][4], "Venta del 30")

    def test_seeding_primer_usuario(self):
        # El setup inicializa la bd, por lo que JuanP ya debería existir
        self.assertTrue(database.verificar_credenciales("JuanP", "30759832"))
        self.assertFalse(database.verificar_credenciales("JuanP", "incorrect_password"))
        
        user = database.obtener_usuario("JuanP")
        self.assertEqual(user[5], "Creador")

    def test_registrar_y_verificar_usuario(self):
        # Registrar un nuevo usuario
        exito = database.registrar_usuario("testuser", "my_secure_password")
        self.assertTrue(exito)

        # Verificar rol predeterminado Empleado
        user = database.obtener_usuario("testuser")
        self.assertEqual(user[5], "Empleado")

        # Registrar con rol Creador específico
        exito_creator = database.registrar_usuario("creatoruser", "securepass", rol="Creador")
        self.assertTrue(exito_creator)
        user_creator = database.obtener_usuario("creatoruser")
        self.assertEqual(user_creator[5], "Creador")

        # Verificar credenciales válidas
        self.assertTrue(database.verificar_credenciales("testuser", "my_secure_password"))

        # Verificar credenciales inválidas
        self.assertFalse(database.verificar_credenciales("testuser", "wrong_password"))
        self.assertFalse(database.verificar_credenciales("nonexistent", "my_secure_password"))

        # Intentar registrar usuario duplicado
        duplicado = database.registrar_usuario("testuser", "another_password")
        self.assertFalse(duplicado)

    def test_obtener_usuario(self):
        user = database.obtener_usuario("JuanP")
        self.assertIsNotNone(user)
        self.assertEqual(user[1], "JuanP")
        self.assertIsNone(user[3])
        self.assertIsNone(user[4])
        self.assertEqual(user[6], "2026-07-29 12:00:00")
        self.assertEqual(user[7], "2026-07-29 12:00:00")

    def test_obtener_todos_los_usuarios(self):
        users = database.obtener_todos_los_usuarios()
        self.assertTrue(len(users) >= 2)
        usernames = [u[1] for u in users]
        self.assertIn("JuanP", usernames)
        self.assertIn("harl", usernames)

    def test_actualizar_usuario_sin_pass(self):
        user = database.obtener_usuario("JuanP")
        id_user = user[0]
        
        exito = database.actualizar_usuario(id_user, "JuanP_Mod", None, "juanp@example.com", "path/to/foto.png")
        self.assertTrue(exito)
        
        updated = database.obtener_usuario("JuanP_Mod")
        self.assertIsNotNone(updated)
        self.assertEqual(updated[3], "juanp@example.com")
        self.assertEqual(updated[4], "path/to/foto.png")
        
        self.assertTrue(database.verificar_credenciales("JuanP_Mod", "30759832"))

    def test_actualizar_usuario_con_pass(self):
        user = database.obtener_usuario("JuanP")
        id_user = user[0]
        
        exito = database.actualizar_usuario(id_user, "JuanP_Admin", "newpassword123", "admin@example.com", "newpath/avatar.png")
        self.assertTrue(exito)
        
        self.assertFalse(database.verificar_credenciales("JuanP_Admin", "30759832"))
        self.assertTrue(database.verificar_credenciales("JuanP_Admin", "newpassword123"))
        
        updated = database.obtener_usuario("JuanP_Admin")
        self.assertEqual(updated[3], "admin@example.com")
        self.assertEqual(updated[4], "newpath/avatar.png")

    def test_actualizar_ultima_conexion(self):
        database.actualizar_ultima_conexion("JuanP")
        user = database.obtener_usuario("JuanP")
        self.assertNotEqual(user[7], "2026-07-29 12:00:00")

    def test_eliminar_usuario(self):
        database.registrar_usuario("temp_del_user", "pass123")
        user = database.obtener_usuario("temp_del_user")
        self.assertIsNotNone(user)
        database.eliminar_usuario(user[0])
        deleted = database.obtener_usuario("temp_del_user")
        self.assertIsNone(deleted)

    def test_obtener_top_ventas(self):
        # Registrar ventas con descripciones de catálogo
        database.registrar_venta("2026-07-30", 25.0, 15.0, "Venta: Camiseta")
        database.registrar_venta("2026-07-31", 25.0, 15.0, "Venta: Camiseta")
        database.registrar_venta("2026-07-31", 45.0, 25.0, "Venta: Pantalón")
        database.registrar_venta("2026-08-01", 10.0, 5.0, "Sale: Gorra")
        database.registrar_venta("2026-08-01", 25.0, 15.0, "Sale: Camiseta")
        database.registrar_venta("2026-08-01", 100.0, 30.0, "Manual sale description")  # No es de catálogo
        
        top = database.obtener_top_ventas()
        
        # Deben salir ordenados por cantidad vendida: Camiseta (3), Pantalón (1), Gorra (1)
        # La venta manual no debe salir porque su descripción no coincide con el formato
        self.assertEqual(len(top), 3)
        
        self.assertEqual(top[0][0], "Camiseta")
        self.assertEqual(top[0][1], 3)
        self.assertEqual(top[0][2], 75.0)  # 25 + 25 + 25
        self.assertEqual(top[0][3], 45.0)  # 15 + 15 + 15

        self.assertEqual(top[1][0], "Pantalón")
        self.assertEqual(top[1][1], 1)
        self.assertEqual(top[1][2], 45.0)
        self.assertEqual(top[1][3], 25.0)

        self.assertEqual(top[2][0], "Gorra")
        self.assertEqual(top[2][1], 1)
        self.assertEqual(top[2][2], 10.0)
        self.assertEqual(top[2][3], 5.0)

    def test_pago_crud(self):
        # 1. Registrar un pago con detalles serializados en JSON
        items = [{"concepto": "Camisetas x5", "monto": 100.0}, {"concepto": "Pantalones x2", "monto": 50.0}]
        detalles_json = json.dumps(items)
        pago_id = database.registrar_pago("Pago Proveedor X", "2026-08-04", 150.0, detalles_json)
        self.assertIsNotNone(pago_id)
        
        # 2. Obtener pago por ID y deserializar JSON
        pago = database.obtener_pago_por_id(pago_id)
        self.assertIsNotNone(pago)
        self.assertEqual(pago[1], "Pago Proveedor X")
        self.assertEqual(pago[2], "2026-08-04")
        self.assertEqual(pago[3], 150.0)
        
        items_recuperados = json.loads(pago[4])
        self.assertEqual(len(items_recuperados), 2)
        self.assertEqual(items_recuperados[0]["concepto"], "Camisetas x5")
        self.assertEqual(items_recuperados[0]["monto"], 100.0)
        self.assertEqual(items_recuperados[1]["concepto"], "Pantalones x2")
        self.assertEqual(items_recuperados[1]["monto"], 50.0)
        
        # 3. Listar todos los pagos
        todos_pagos = database.obtener_pagos()
        self.assertGreaterEqual(len(todos_pagos), 1)
        self.assertEqual(todos_pagos[0][0], pago_id)
        
        # 4. Actualizar el pago
        items_act = [{"concepto": "Camisetas x10", "monto": 200.0}]
        detalles_json_act = json.dumps(items_act)
        database.actualizar_pago(pago_id, "Pago Proveedor X Editado", "2026-08-05", 200.0, detalles_json_act)
        pago_act = database.obtener_pago_por_id(pago_id)
        self.assertEqual(pago_act[1], "Pago Proveedor X Editado")
        self.assertEqual(pago_act[2], "2026-08-05")
        self.assertEqual(pago_act[3], 200.0)
        
        items_act_rec = json.loads(pago_act[4])
        self.assertEqual(len(items_act_rec), 1)
        self.assertEqual(items_act_rec[0]["concepto"], "Camisetas x10")
        self.assertEqual(items_act_rec[0]["monto"], 200.0)
        
        # 5. Eliminar el pago
        database.eliminar_pago(pago_id)
        pago_del = database.obtener_pago_por_id(pago_id)
        self.assertIsNone(pago_del)

if __name__ == "__main__":
    unittest.main()
