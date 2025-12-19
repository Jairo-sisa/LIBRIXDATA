
# controllers/funciones_prestamos.py
from conexion.conexionBD import connectionBD
from datetime import date

def lista_prestamosBD():
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                sql = """
                SELECT p.*, u.cedula, u.nombres, u.apellidos, l.titulo
                FROM prestamos p
                LEFT JOIN usuarios u ON u.id_usuario = p.id_usuario
                LEFT JOIN libros l ON l.id_libro = p.id_libro
                ORDER BY p.id_prestamo DESC
                """
                cursor.execute(sql)
                return cursor.fetchall()
    except Exception as e:
        print(f"error lista_prestamosBD: {e}")
        return []

def lista_prestamos_por_usuario(id_usuario):
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                sql = """
                SELECT p.*, l.titulo
                FROM prestamos p
                LEFT JOIN libros l ON l.id_libro = p.id_libro
                WHERE p.id_usuario=%s
                ORDER BY p.id_prestamo DESC
                """
                cursor.execute(sql, (id_usuario,))
                return cursor.fetchall()
    except Exception as e:
        print(f"error lista_prestamos_por_usuario: {e}")
        return []

def crear_prestamoBD(id_usuario, id_libro, fecha_prestamo=None, fecha_devolucion=None):
    try:
        fecha_prestamo = fecha_prestamo or date.today()
        with connectionBD() as conexion:
            with conexion.cursor() as cursor:
                sql = "INSERT INTO prestamos (id_usuario, id_libro, fecha_prestamo, fecha_devolucion, estado) VALUES (%s,%s,%s,%s,'PRESTADO')"
                cursor.execute(sql, (id_usuario, id_libro, fecha_prestamo, fecha_devolucion))
                conexion.commit()
                # disminuir stock libro
                cursor.execute("UPDATE libros SET stock = stock - 1 WHERE id_libro=%s AND stock>0", (id_libro,))
                conexion.commit()
                return cursor.rowcount
    except Exception as e:
        print(f"error crear_prestamoBD: {e}")
        return None

def devolver_prestamoBD(id_prestamo):
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                # obtener prestamo
                cursor.execute("SELECT id_libro FROM prestamos WHERE id_prestamo=%s", (id_prestamo,))
                row = cursor.fetchone()
                if not row:
                    return 0
                id_libro = row['id_libro']
                # actualizar prestamo
                cursor.execute("UPDATE prestamos SET estado='DEVUELTO' WHERE id_prestamo=%s", (id_prestamo,))
                conexion.commit()
                # incrementar stock
                cursor.execute("UPDATE libros SET stock = stock + 1 WHERE id_libro=%s", (id_libro,))
                conexion.commit()
                return 1
    except Exception as e:
        print(f"error devolver_prestamoBD: {e}")
        return None
