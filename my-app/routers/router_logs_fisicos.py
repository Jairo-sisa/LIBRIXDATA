# my-app/routers/router_logs_fisicos.py
from app import app
from flask import render_template, session
from controllers.funciones_logs_fisicos import obtener_logs_fisicos
from controllers.funciones_permisos import require_rol

@app.route('/logs-fisicos')
@require_rol([1])  # SOLO ADMIN
def ver_logs_fisicos():
    try:
        logs = obtener_logs_fisicos()
        
        # Formatear fecha para mejor visualización
        for log in logs:
            if log['fecha']:
                log['fecha_formateada'] = log['fecha'].strftime('%d/%m/%Y %H:%M:%S')
        
        return render_template(
            'public/logs/fisicos.html',
            logs=logs,
            dataLogin={'rol': session.get('rol')}
        )
    except Exception as e:
        print(f"Error en ruta logs-fisicos: {e}")
        return render_template('error.html', error=str(e))
