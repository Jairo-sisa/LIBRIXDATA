
# router_login.py
# ============================
#   R U T A   L O G I N
# ============================

# my-app/routers/router_login.py (o donde tengas tu login)
from app import app
from flask import render_template, request, redirect, url_for, flash, session
from conexion.conexionBD import connectionBD
from werkzeug.security import check_password_hash
from controllers.funciones_logs_logicos import registrar_log_logico
from controllers.funciones_correo import validar_codigo_2fa, generar_codigo_6_digitos, guardar_codigo_2fa, enviar_codigo_2fa
import random
import string

# Diccionario temporal para códigos 2FA (en producción usar Redis o DB)
temp_2fa_codes = {}

def generar_codigo_2fa():
    """Genera un código de 6 dígitos para 2FA"""
    return ''.join(random.choices(string.digits, k=6))

# ============================
#   INICIAR SESIÓN
# ============================

# my-app/routers/router_login.py - FUNCIÓN LOGIN CORREGIDA
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identificador = request.form.get('cedula', '').strip()
        password = request.form.get('password', '')

        # 1. Buscar usuario por cédula O correo
        conn = connectionBD()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id_usuario, nombres, apellidos, cedula, correo, contrasena_hash, id_rol 
            FROM usuarios 
            WHERE cedula = %s OR correo = %s
        """, (identificador, identificador))
        user = cursor.fetchone()
        conn.close()

        if user:
            # 2. Verificar contraseña
            stored_hash = user.get('contrasena_hash') or user.get('password', '')
            valid = False
            try:
                from werkzeug.security import check_password_hash
                valid = check_password_hash(stored_hash, password)
            except:
                valid = (stored_hash == password)  # Fallback para hashes viejos

            if valid:
                # 3. GENERAR y ENVIAR CÓDIGO 2FA PARA TODOS LOS USUARIOS
                from controllers.funciones_correo import generar_codigo_6_digitos, guardar_codigo_2fa, enviar_codigo_2fa 
                codigo_2fa = generar_codigo_6_digitos()
                
                # Guardar código temporalmente (en producción se guarda en BD)
                guardar_codigo_2fa(user['id_usuario'], codigo_2fa)
                
                # Obtener el correo del usuario DESDE LA BASE DE DATOS (dinámico)
                correo_destino = user.get('correo')
                if correo_destino:
                    nombre_usuario = f"{user['nombres']} {user['apellidos']}"
                    enviar_codigo_2fa(correo_destino, nombre_usuario, codigo_2fa)
                    
                    # Guardar ID de usuario temporal en sesión para verificación
                    session['2fa_user_id'] = user['id_usuario']
                    session['2fa_user_data'] = user  # Guardar datos temporalmente
                    
                    flash("Se ha enviado un código de verificación a tu correo", "info")
                    return redirect(url_for('login_2fa'))  # Redirigir a la página del código
                else:
                    flash("Usuario no tiene correo registrado para enviar 2FA", "error")
            else:
                flash("Credenciales incorrectas", "error")
        else:
            flash("Usuario no encontrado", "error")
        
        return render_template('public/login/login.html')
    
    return render_template('public/login/login.html')

@app.route('/login/2fa', methods=['GET', 'POST'])
def login_2fa():
    if request.method == 'POST':
        codigo = request.form.get('codigo_2fa', '').strip()
        
        if '2fa_user_id' in session:
            user_id = session['2fa_user_id']
            
            # ✅ VALIDAR DESDE BASE DE DATOS (función corregida)
            if validar_codigo_2fa(user_id, codigo):
                # Obtener usuario completo
                conn = connectionBD()
                cursor = conn.cursor(dictionary=True)
                cursor.execute("""
                    SELECT u.*, r.nombre as nombre_rol 
                    FROM usuarios u
                    LEFT JOIN roles r ON u.id_rol = r.id_rol
                    WHERE id_usuario = %s
                """, (user_id,))
                user = cursor.fetchone()
                conn.close()
                
                if user:
                    # Crear sesión completa
                    session.clear()
                    session['conectado'] = True
                    session['id'] = user['id_usuario']
                    session['rol'] = user['id_rol']
                    session['nombre_rol'] = user.get('nombre_rol', 'Usuario')
                    session['nombres'] = user['nombres']
                    session['apellidos'] = user['apellidos']
                    session['cedula'] = user['cedula']
                    session['correo'] = user.get('correo', '')
                    
                    # Actualizar último login
                    try:
                        conn = connectionBD()
                        cursor = conn.cursor()
                        cursor.execute("""
                            UPDATE usuarios 
                            SET ultimo_login = NOW() 
                            WHERE id_usuario = %s
                        """, (user_id,))
                        conn.commit()
                        conn.close()
                    except:
                        pass
                    
                    # Registrar log
                    registrar_log_logico(
                        user['id_usuario'],
                        user.get('correo', ''),
                        'LOGIN_EXITOSO_2FA',
                        f'Inicio de sesión con 2FA exitoso - IP: {request.remote_addr}'
                    )
                    
                    flash("✅ Verificación en dos pasos exitosa", "success")
                    return redirect(url_for('home'))
            
            flash("❌ Código de verificación incorrecto o expirado", "error")
        
        return redirect(url_for('login_2fa'))
    
    return render_template('public/login/login_2fa.html')
# ============================
#   CERRAR SESIÓN
# ============================

@app.route('/closed-session')
def cerrarSesion():
    # Registrar log de cierre de sesión
    registrar_log_logico(
        session.get('id'),
        session.get('correo'),
        'LOGOUT',
        'Cierre de sesión del sistema'
    )
    session.clear()
    flash("Sesión cerrada correctamente", "success")
    return redirect(url_for('login'))
# ============================
# FIN DEL ARCHIVO
# ============================