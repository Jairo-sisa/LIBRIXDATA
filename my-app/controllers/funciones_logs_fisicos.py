# my-app/controllers/funciones_logs_fisicos.py
from conexion.conexionBD import connectionBD
import datetime

def registrar_log_fisico(id_usuario, rfid_usado, evento, detalle=''):
    """
    Registra un log físico de acceso (ENTRADA/SALIDA/DENEGADO)
    """
    try:
        with connectionBD() as conexion:
            with conexion.cursor() as cursor:
                sql = """
                    INSERT INTO log_accesos
                    (id_usuario, rfid_usado, evento, detalle)
                    VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (id_usuario, rfid_usado, evento, detalle))
                conexion.commit()
                print(f"✓ Log físico registrado: {evento} - RFID: {rfid_usado}")
                return True
    except Exception as e:
        print(f"✗ Error al registrar log físico: {e}")
        return False

def obtener_logs_fisicos():
    """
    Obtiene todos los logs físicos con información del usuario
    """
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                sql = """
                    SELECT 
                        l.id_log,
                        l.fecha,
                        l.evento,
                        l.rfid_usado,
                        l.detalle,
                        u.cedula,
                        u.nombres,
                        u.apellidos,
                        r.nombre as nombre_rol
                    FROM log_accesos l
                    LEFT JOIN usuarios u ON u.id_usuario = l.id_usuario
                    LEFT JOIN roles r ON r.id_rol = u.id_rol
                    ORDER BY l.fecha DESC
                """
                cursor.execute(sql)
                logs = cursor.fetchall()
                print(f"✓ Logs físicos obtenidos: {len(logs)} registros")
                return logs
    except Exception as e:
        print(f"✗ Error al obtener logs físicos: {e}")
        return []
