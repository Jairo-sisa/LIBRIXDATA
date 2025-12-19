
# my-app/routers/router_auth.py - VERSIÓN CORREGIDA
from app import app
from flask import render_template, request, redirect, url_for, flash, session
from conexion.conexionBD import connectionBD
from werkzeug.security import check_password_hash
from controllers.funciones_logs_logicos import registrar_log_logico
from controllers.funciones_correo import (
    generar_codigo_6_digitos, guardar_codigo_2fa, 
    enviar_codigo_2fa, validar_codigo_2fa
)

# AÑADE ESTA RUTA PARA REENVIAR CÓDIGO
@app.route('/reenviar-codigo', methods=['GET', 'POST'])
def reenviar_codigo():
    """Reenvía el código de verificación MFA"""
    if '2fa_user_id' not in session:
        flash("Sesión de verificación no encontrada", "error")
        return redirect(url_for('login'))
    
    user_id = session['2fa_user_id']
    
    try:
        # Obtener datos del usuario desde la BD
        conn = connectionBD()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id_usuario, nombres, apellidos, correo 
            FROM usuarios 
            WHERE id_usuario = %s
        """, (user_id,))
        user = cursor.fetchone()
        conn.close()
        
        if not user:
            flash("Usuario no encontrado", "error")
            return redirect(url_for('login'))
        
        # Generar NUEVO código
        nuevo_codigo = generar_codigo_6_digitos()
        
        # ✅ GUARDAR NUEVO CÓDIGO EN BD (función corregida)
        if not guardar_codigo_2fa(user_id, nuevo_codigo):
            flash("Error al generar nuevo código", "error")
            return redirect(url_for('login_2fa'))
        
        # Enviar nuevo correo
        correo_destino = user.get('correo')
        if correo_destino:
            nombre_completo = f"{user['nombres']} {user['apellidos']}"
            if enviar_codigo_2fa(correo_destino, nombre_completo, nuevo_codigo):
                flash("✅ Se ha reenviado un nuevo código a tu correo", "success")
                registrar_log_logico(
                    user_id,
                    correo_destino,
                    'MFA_REENVIADO',
                    'Código MFA reenviado por usuario'
                )
            else:
                flash("Error al enviar el correo", "error")
        else:
            flash("Usuario no tiene correo registrado", "error")
        
        return redirect(url_for('login_2fa'))
        
    except Exception as e:
        print(f"Error en reenviar_codigo: {e}")
        flash("Error interno al reenviar código", "error")
        return redirect(url_for('login_2fa'))


@app.route('/login/cedula', methods=['POST'])
def login_cedula():
    """Login con cédula - CON MFA ACTIVADO"""
    cedula = request.form.get('cedula', '').strip()
    password = request.form.get('password', '')

    if not cedula or not password:
        flash("Por favor complete todos los campos", "error")
        return redirect(url_for('login'))
    
    conn = connectionBD()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT u.*, r.nombre as nombre_rol
        FROM usuarios u
        JOIN roles r ON u.id_rol = r.id_rol
        WHERE u.cedula = %s
    """, (cedula,))

    user = cursor.fetchone()
    conn.close()

    if user:
        stored_hash = user.get('contrasena_hash') or user.get('password', '')
        valid = False

        try:
            valid = check_password_hash(stored_hash, password)
        except:
            valid = (stored_hash == password)

        if valid:
            # ✅ PASAJE 1: GENERAR Y ENVIAR CÓDIGO MFA
            codigo_2fa = generar_codigo_6_digitos()
            
            # Guardar código temporalmente
            guardar_codigo_2fa(user['id_usuario'], codigo_2fa)
            
            # Obtener correo del usuario DESDE LA BD (dinámico)
            correo_destino = user.get('correo')
            if correo_destino:
                nombre_completo = f"{user['nombres']} {user['apellidos']}"
                if enviar_codigo_2fa(correo_destino, nombre_completo, codigo_2fa):
                    # Guardar datos temporales en sesión (NO iniciar sesión aún)
                    session['2fa_user_id'] = user['id_usuario']
                    session['2fa_user_data'] = {
                        'id': user['id_usuario'],
                        'rol': user['id_rol'],
                        'nombres': user['nombres'],
                        'apellidos': user['apellidos'],
                        'cedula': user['cedula'],
                        'correo': user.get('correo', '')
                    }
                    
                    registrar_log_logico(
                        user['id_usuario'],
                        user.get('correo', ''),
                        'LOGIN_CEDULA_MFA_ENVIADO',
                        f'Código MFA enviado - IP: {request.remote_addr}'
                    )
                    
                    flash("Se ha enviado un código de verificación a tu correo", "info")
                    return redirect(url_for('login_2fa'))
                else:
                    flash("Error al enviar el código de verificación", "error")
                    return redirect(url_for('login'))
            else:
                flash("Usuario no tiene correo registrado", "error")
                return redirect(url_for('login'))
        else:
            # Credenciales incorrectas
            registrar_log_logico(
                None,
                cedula,
                'LOGIN_CEDULA_FALLIDO',
                f'Intento fallido con cédula - IP: {request.remote_addr}'
            )
            flash("Cédula o contraseña incorrectos", "error")
            return redirect(url_for('login'))
    
    flash("Usuario no encontrado", "error")
    return redirect(url_for('login'))

@app.route('/login/correo', methods=['POST'])
def login_correo():
    """Login con correo electrónico - CON MFA ACTIVADO"""
    correo = request.form.get('correo', '').strip().lower()
    password = request.form.get('password', '')

    if not correo or not password:
        flash("Por favor complete todos los campos", "error")
        return redirect(url_for('login'))
    
    conn = connectionBD()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT u.*, r.nombre as nombre_rol
        FROM usuarios u
        JOIN roles r ON u.id_rol = r.id_rol
        WHERE LOWER(u.correo) = %s
    """, (correo,))

    user = cursor.fetchone()
    conn.close()

    if user:
        stored_hash = user.get('contrasena_hash') or user.get('password', '')
        valid = False

        try:
            valid = check_password_hash(stored_hash, password)
        except:
            valid = (stored_hash == password)

        if valid:
            # ✅ PASAJE 1: GENERAR Y ENVIAR CÓDIGO MFA
            codigo_2fa = generar_codigo_6_digitos()
            
            # Guardar código temporalmente
            guardar_codigo_2fa(user['id_usuario'], codigo_2fa)
            
            # Obtener correo del usuario DESDE LA BD (dinámico)
            correo_destino = user.get('correo')
            if correo_destino:
                nombre_completo = f"{user['nombres']} {user['apellidos']}"
                if enviar_codigo_2fa(correo_destino, nombre_completo, codigo_2fa):
                    # Guardar datos temporales en sesión (NO iniciar sesión aún)
                    session['2fa_user_id'] = user['id_usuario']
                    session['2fa_user_data'] = {
                        'id': user['id_usuario'],
                        'rol': user['id_rol'],
                        'nombres': user['nombres'],
                        'apellidos': user['apellidos'],
                        'cedula': user['cedula'],
                        'correo': user.get('correo', '')
                    }
                    
                    registrar_log_logico(
                        user['id_usuario'],
                        user.get('correo', ''),
                        'LOGIN_CORREO_MFA_ENVIADO',
                        f'Código MFA enviado - IP: {request.remote_addr}'
                    )
                    
                    flash("Se ha enviado un código de verificación a tu correo", "info")
                    return redirect(url_for('login_2fa'))
                else:
                    flash("Error al enviar el código de verificación", "error")
                    return redirect(url_for('login'))
            else:
                flash("Usuario no tiene correo registrado", "error")
                return redirect(url_for('login'))
        else:
            # Credenciales incorrectas
            registrar_log_logico(
                None,
                correo,
                'LOGIN_CORREO_FALLIDO',
                f'Intento fallido con correo - IP: {request.remote_addr}'
            )
            flash("Correo o contraseña incorrectos", "error")
            return redirect(url_for('login'))
    
    flash("Usuario no encontrado", "error")
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    """Cerrar sesión"""
    if 'id' in session:
        registrar_log_logico(
            session.get('id'),
            session.get('correo'),
            'LOGOUT',
            'Cierre de sesión manual'
        )
        session.clear()
        flash("Sesión cerrada correctamente", "success")
    return redirect(url_for('login'))

