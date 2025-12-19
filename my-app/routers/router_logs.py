# my-app/routers/router_logs.py
# ============================
from app import app
from flask import render_template, session, send_file
from controllers.funciones_logs_logicos import obtener_logs_logicos, exportar_logs_excel
from controllers.funciones_permisos import require_rol
import os

@app.route('/logs-logicos')
@require_rol([1])  # SOLO ADMIN
def ver_logs_logicos():
    try:
        # Usa la función corregida
        logs = obtener_logs_logicos()
        
        # Depuración: Ver qué datos llegan
        print(f"Datos de logs en la ruta: {len(logs) if logs else 0} registros")
        if logs:
            print(f"Primer log: {logs[0]}")
        
        return render_template(
            'public/logs/logicos.html',
            logs=logs,
            dataLogin={'rol': session.get('rol')}
        )
    except Exception as e:
        print(f"Error en ruta logs-logicos: {e}")
        return render_template('error.html', error=str(e))

# ============================
# RUTA DE PRUEBA PARA LOGS
# ============================

@app.route('/test-logs')
def test_logs():
    """Endpoint para probar los logs"""
    from controllers.funciones_logs_logicos import registrar_log_logico, obtener_logs_logicos
    
    # Test 1: Registrar un log de prueba
    test_result = registrar_log_logico(
        1,  # ID de usuario de prueba
        'test@example.com',
        'LOGIN_EXITOSO',
        'Este es un log de prueba desde /test-logs'
    )
    
    # Test 2: Obtener logs
    logs = obtener_logs_logicos()
    
    # Mostrar resultados simples
    return f"""
    <h1>Prueba de Logs</h1>
    <p>Registro exitoso: {test_result}</p>
    <p>Total de logs: {len(logs)}</p>
    <p><a href="/logs-logicos">Ver logs completos</a></p>
    """

@app.route('/logs-logicos/exportar-excel')
@require_rol([1])
def exportar_logs_excel_route():
    """Exporta logs a Excel"""
    try:
        filepath, filename = exportar_logs_excel()
        
        if filepath and os.path.exists(filepath):
            return send_file(
                filepath,
                as_attachment=True,
                download_name=filename,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
        else:
            return "Error al generar archivo Excel", 500
    except Exception as e:
        print(f"Error exportando logs a Excel: {e}")
        return "Error interno", 500

# ============================
# FIN DEL ARCHIVO
# ============================