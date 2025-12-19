
# my-app/controllers/funciones_logs_logicos.py
from conexion.conexionBD import connectionBD
from datetime import datetime, timedelta
import openpyxl
from flask import send_file
import os

def registrar_log_logico(id_usuario, correo, evento, detalle=''):
    try:
        with connectionBD() as conexion:
            with conexion.cursor() as cursor:
                sql = """
                    INSERT INTO log_accesos_sistema
                    (id_usuario, correo, evento, detalle)
                    VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (id_usuario, correo, evento, detalle))
                conexion.commit()
                print(f"✓ Log registrado: {evento} para usuario {id_usuario}")
                return True
    except Exception as e:
        print(f"✗ Error al registrar log lógico: {e}")
        return False

def obtener_logs_logicos():
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                sql = """
                    SELECT 
                        l.id_log,
                        l.fecha,
                        l.evento,
                        l.detalle,
                        l.correo,
                        u.cedula,
                        u.nombres,
                        u.apellidos
                    FROM log_accesos_sistema l
                    LEFT JOIN usuarios u ON u.id_usuario = l.id_usuario
                    ORDER BY l.fecha DESC
                """
                cursor.execute(sql)
                logs = cursor.fetchall()
                print(f"✓ Logs obtenidos: {len(logs)} registros")
                
                # Convertir a zona horaria de Ecuador (GMT-5) si es necesario
                for log in logs:
                    if log['fecha']:
                        # Restar 5 horas para Ecuador (si la BD está en UTC)
                        log['fecha_ecuador'] = log['fecha'] - timedelta(hours=5)
                
                return logs
    except Exception as e:
        print(f"✗ Error al obtener logs lógicos: {e}")
        return []

# Función de depuración adicional
def verificar_logs_en_bd():
    """Verifica cuántos logs hay en la base de datos"""
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT COUNT(*) as total FROM log_accesos_sistema")
                result = cursor.fetchone()
                print(f"Total de logs en BD: {result['total']}")
                return result['total']
    except Exception as e:
        print(f"Error al verificar logs: {e}")
        return 0
    
def exportar_logs_excel():
    """Exporta todos los logs a un archivo Excel"""
    try:
        logs = obtener_logs_logicos()
        
        # Crear libro de Excel
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Logs de Acceso"
        
        # Encabezados
        headers = ["ID", "Fecha", "Usuario", "Cédula", "Correo", "Evento", "Detalle"]
        ws.append(headers)
        
        # Agregar datos
        for log in logs:
            fecha_formateada = log['fecha'].strftime('%Y-%m-%d %H:%M:%S') if log['fecha'] else ''
            usuario = f"{log['nombres']} {log['apellidos']}" if log['nombres'] else 'Usuario no identificado'
            
            ws.append([
                log['id_log'],
                fecha_formateada,
                usuario,
                log.get('cedula', ''),
                log.get('correo', ''),
                log['evento'],
                log.get('detalle', '')
            ])
        
        # Estilos
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2)
            ws.column_dimensions[column].width = adjusted_width
        
        # Guardar archivo
        fecha_actual = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"logs_acceso_{fecha_actual}.xlsx"
        filepath = os.path.join('static', 'downloads', filename)
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        wb.save(filepath)
        return filepath, filename
        
    except Exception as e:
        print(f"Error al exportar logs a Excel: {e}")
        return None, None

# ============================
# FIN DEL ARCHIVO
# ============================
