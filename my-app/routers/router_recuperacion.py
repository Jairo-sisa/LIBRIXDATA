# my-app/routers/router_recuperacion.py
from app import app
from flask import render_template, request, redirect, url_for, flash, session
from conexion.conexionBD import connectionBD
from werkzeug.security import generate_password_hash, check_password_hash
from controllers.funciones_correo import (
    enviar_codigo_recuperacion, generar_codigo_verificacion,
    guardar_codigo_recuperacion, validar_codigo_recuperacion
)
from controllers.funciones_logs_logicos import registrar_log_logico
import re

@app.route('/olvide-contrasena', methods=['GET', 'POST'])
def olvide_contrasena():
    """Página para solicitar recuperación de contraseña"""
    if request.method == 'POST':
        correo = request.form.get('correo', '').strip().lower()
        
        if not correo:
            flash("Por favor ingresa tu correo electrónico", "error")
            return redirect(url_for('olvide_contrasena'))
        
        # Buscar usuario por correo
        try:
            with connectionBD() as conn:
                with conn.cursor(dictionary=True) as cursor:
                    cursor.execute("""
                        SELECT id_usuario, nombres, apellidos, correo 
                        FROM usuarios 
                        WHERE LOWER(correo) = %s
                    """, (correo,))
                    usuario = cursor.fetchone()
                    
                    if usuario:
                        # Generar y enviar código
                        codigo = generar_codigo_verificacion(6)
                        
                        # Guardar código temporalmente (en producción usar BD)
                        guardar_codigo_recuperacion(correo, codigo)
                        
                        # Enviar correo
                        nombre_completo = f"{usuario['nombres']} {usuario['apellidos']}"
                        if enviar_codigo_recuperacion(correo, nombre_completo, codigo):
                            flash("Se ha enviado un código de recuperación a tu correo", "success")
                            session['correo_recuperacion'] = correo
                            return redirect(url_for('verificar_codigo_recuperacion'))
                        else:
                            flash("Error al enviar el correo. Intenta nuevamente.", "error")
                    else:
                        flash("No existe una cuenta con ese correo electrónico", "error")
                        
        except Exception as e:
            print(f"Error en recuperación: {e}")
            flash("Error en el servidor. Intenta más tarde.", "error")
        
        return redirect(url_for('olvide_contrasena'))
    
    return render_template('public/login/olvide_contrasena.html')

@app.route('/verificar-codigo-recuperacion', methods=['GET', 'POST'])
def verificar_codigo_recuperacion():
    """Página para verificar el código de recuperación"""
    if 'correo_recuperacion' not in session:
        flash("Primero solicita la recuperación de contraseña", "error")
        return redirect(url_for('olvide_contrasena'))
    
    if request.method == 'POST':
        codigo = request.form.get('codigo', '').strip().upper()
        correo = session['correo_recuperacion']
        
        if not codigo or len(codigo) != 6:
            flash("El código debe tener 6 caracteres", "error")
            return redirect(url_for('verificar_codigo_recuperacion'))
        
        # Validar código
        if validar_codigo_recuperacion(correo, codigo):
            session['codigo_verificado'] = True
            flash("✅ Código verificado correctamente", "success")
            return redirect(url_for('restablecer_contrasena'))
        else:
            flash("❌ Código inválido o expirado", "error")
        
        return redirect(url_for('verificar_codigo_recuperacion'))
    
    return render_template('public/login/verificar_codigo.html')

@app.route('/restablecer-contrasena', methods=['GET', 'POST'])
def restablecer_contrasena():
    """Página para establecer nueva contraseña"""
    if 'correo_recuperacion' not in session or not session.get('codigo_verificado'):
        flash("Acceso no autorizado", "error")
        return redirect(url_for('olvide_contrasena'))
    
    if request.method == 'POST':
        nueva_contrasena = request.form.get('nueva_contrasena', '')
        confirmar_contrasena = request.form.get('confirmar_contrasena', '')
        correo = session['correo_recuperacion']
        
        # Validar que las contraseñas coincidan
        if nueva_contrasena != confirmar_contrasena:
            flash("Las contraseñas no coinciden", "error")
            return redirect(url_for('restablecer_contrasena'))
        
        # Validar fortaleza de la contraseña (12 caracteres)
        if (len(nueva_contrasena) < 12 or
            not re.search(r'[A-Z]', nueva_contrasena) or
            not re.search(r'\d', nueva_contrasena) or
            not re.search(r'[^A-Za-z0-9]', nueva_contrasena)):
            flash("La contraseña debe tener al menos 12 caracteres, una mayúscula, un número y un símbolo", "error")
            return redirect(url_for('restablecer_contrasena'))
        
        try:
            with connectionBD() as conn:
                with conn.cursor() as cursor:
                    # Hashear nueva contraseña
                    contrasena_hash = generate_password_hash(nueva_contrasena)
                    
                    # Actualizar contraseña en la base de datos
                    cursor.execute("""
                        UPDATE usuarios 
                        SET contrasena_hash = %s 
                        WHERE LOWER(correo) = %s
                    """, (contrasena_hash, correo))
                    
                    conn.commit()
                    
                    # Registrar log
                    cursor.execute("SELECT id_usuario FROM usuarios WHERE LOWER(correo) = %s", (correo,))
                    usuario = cursor.fetchone()
                    
                    if usuario:
                        registrar_log_logico(
                            usuario['id_usuario'],
                            correo,
                            'CONTRASENA_RESTABLECIDA',
                            'Contraseña restablecida mediante recuperación'
                        )
                    
                    # Limpiar sesión
                    session.pop('correo_recuperacion', None)
                    session.pop('codigo_verificado', None)
                    
                    flash("✅ Contraseña actualizada correctamente. Ya puedes iniciar sesión.", "success")
                    return redirect(url_for('login'))
                    
        except Exception as e:
            print(f"Error al actualizar contraseña: {e}")
            flash("Error al actualizar la contraseña", "error")
        
        return redirect(url_for('restablecer_contrasena'))
    
    return render_template('public/login/restablecer_contrasena.html')
# ============================
# FIN DEL ARCHIVO
# ============================