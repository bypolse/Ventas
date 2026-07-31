import unittest
import os
import tempfile
import sqlite3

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

if __name__ == "__main__":
    unittest.main()
