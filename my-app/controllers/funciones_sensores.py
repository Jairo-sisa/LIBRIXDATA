
#funciones_sensores.py
from conexion.conexionBD import connectionBD

def lista_sensoresBD():
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT * FROM sensores ORDER BY id_sensor DESC")
                return cursor.fetchall()
    except Exception as e:
        print("ERROR lista_sensoresBD:", e)
        return []

def obtener_sensorBD(id_sensor):
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT * FROM sensores WHERE id_sensor = %s", (id_sensor,))
                return cursor.fetchone()
    except Exception as e:
        print("ERROR obtener_sensorBD:", e)
        return None

def crear_sensorBD(nombre, tipo, ubicacion, descripcion):
    try:
        with connectionBD() as conexion:
            with conexion.cursor() as cursor:
                sql = "INSERT INTO sensores (nombre, tipo, ubicacion, descripcion) VALUES (%s, %s, %s, %s)"
                cursor.execute(sql, (nombre, tipo, ubicacion, descripcion))
                conexion.commit()
                return cursor.rowcount
    except Exception as e:
        print("ERROR crear_sensorBD:", e)
        return None

def actualizar_sensorBD(id_sensor, nombre, tipo, ubicacion, descripcion):
    try:
        with connectionBD() as conexion:
            with conexion.cursor() as cursor:
                sql = "UPDATE sensores SET nombre=%s, tipo=%s, ubicacion=%s, descripcion=%s WHERE id_sensor=%s"
                cursor.execute(sql, (nombre, tipo, ubicacion, descripcion, id_sensor))
                conexion.commit()
                return cursor.rowcount
    except Exception as e:
        print("ERROR actualizar_sensorBD:", e)
        return None

def eliminar_sensorBD(id_sensor):
    try:
        with connectionBD() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("DELETE FROM sensores WHERE id_sensor=%s", (id_sensor,))
                conexion.commit()
                return cursor.rowcount
    except Exception as e:
        print("ERROR eliminar_sensorBD:", e)
        return None
