# my-app/controllers/funciones_correo.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import random
import string
from datetime import datetime, timedelta
import ssl
from conexion.conexionBD import connectionBD

# ==============================================
# CONFIGURACIÓN DE GMAIL
# ==============================================
# ¡IMPORTANTE! Reemplaza estos valores con los tuyos:
GMAIL_USER = "eduardotonato04@gmail.com"  # Tu correo Gmail completo
GMAIL_APP_PASSWORD = "ztnurlfgqjncuawu"  # La contraseña de aplicación de 16 caracteres

def enviar_correo(destinatario, asunto, cuerpo_html, cuerpo_texto=""):
    """
    Envía un correo usando Gmail SMTP
    
    Args:
        destinatario (str): Correo del destinatario
        asunto (str): Asunto del correo
        cuerpo_html (str): Cuerpo del correo en HTML
        cuerpo_texto (str): Cuerpo alternativo en texto plano
    
    Returns:
        bool: True si se envió correctamente, False si hubo error
    """
    try:
        # Crear el mensaje
        mensaje = MIMEMultipart("alternative")
        mensaje["Subject"] = asunto
        mensaje["From"] = GMAIL_USER
        mensaje["To"] = destinatario
        
        # Convertir el cuerpo a partes MIME
        parte_texto = MIMEText(cuerpo_texto, "plain")
        parte_html = MIMEText(cuerpo_html, "html")
        
        # Agregar las partes al mensaje
        mensaje.attach(parte_texto)
        mensaje.attach(parte_html)
        
        # Crear conexión segura con el servidor SMTP de Gmail
        context = ssl.create_default_context()
        
        with smtplib.SMTP("smtp.gmail.com", 587) as servidor:
            servidor.starttls(context=context)  # Encriptar la conexión
            servidor.login(GMAIL_USER, GMAIL_APP_PASSWORD)  # Iniciar sesión
            servidor.sendmail(GMAIL_USER, destinatario, mensaje.as_string())  # Enviar
        
        print(f"✅ Correo enviado a: {destinatario}")
        return True
        
    except Exception as e:
        print(f"❌ Error al enviar correo: {e}")
        return False

def generar_codigo_6_digitos():
    """Genera un código de 6 dígitos numéricos"""
    return ''.join(random.choices(string.digits, k=6))

def generar_codigo_verificacion(longitud=6):
    """Genera un código alfanumérico"""
    caracteres = string.ascii_uppercase + string.digits
    return ''.join(random.choices(caracteres, k=longitud))

def enviar_codigo_2fa(correo_usuario, nombre_usuario, codigo_2fa):
    """Envía código de verificación en dos pasos - CORREO DINÁMICO"""
    asunto = "🔒 Código de Verificación en Dos Pasos - LIBRIXDATA"
    
    cuerpo_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #1A3B6E 0%, #2B76B9 100%); 
                     color: white; padding: 20px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ padding: 30px; background-color: #f9f9f9; border-radius: 0 0 10px 10px; }}
            .codigo {{ font-size: 32px; font-weight: bold; letter-spacing: 10px; 
                      text-align: center; color: #1A3B6E; padding: 20px; 
                      background-color: #e8f4fc; border-radius: 5px; margin: 20px 0; }}
            .advertencia {{ background-color: #fff3cd; border-left: 4px solid #ffc107; 
                          padding: 15px; margin: 20px 0; border-radius: 5px; }}
            .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h2>LIBRIXDATA</h2>
                <p>Sistema de Gestión Bibliotecaria Seguro</p>
            </div>
            <div class="content">
                <h3>Hola, {nombre_usuario} 👋</h3>
                <p>Has solicitado iniciar sesión en tu cuenta. Para completar el proceso, 
                   utiliza el siguiente código de verificación:</p>
                
                <div class="codigo">{codigo_2fa}</div>
                
                <div class="advertencia">
                    <strong>⚠️ Importante:</strong>
                    <ul>
                        <li>Este código es válido por 10 minutos</li>
                        <li>No compartas este código con nadie</li>
                        <li>Si no solicitaste este código, ignora este mensaje</li>
                    </ul>
                </div>
                
                <p>Si no reconoces esta actividad, por favor contacta al administrador del sistema 
                   inmediatamente.</p>
                
                <p>Saludos cordiales,<br>
                <strong>Equipo de Seguridad LIBRIXDATA</strong></p>
            </div>
            <div class="footer">
                <p>Este es un mensaje automático, por favor no respondas a este correo.</p>
                <p>© {datetime.now().year} LIBRIXDATA - Todos los derechos reservados</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    cuerpo_texto = f"""
    Código de Verificación en Dos Pasos - LIBRIXDATA
    
    Hola {nombre_usuario},
    
    Has solicitado iniciar sesión en tu cuenta. 
    Tu código de verificación es: {codigo_2fa}
    
    Este código es válido por 10 minutos.
    No compartas este código con nadie.
    
    Si no solicitaste este código, ignora este mensaje.
    
    Saludos,
    Equipo de Seguridad LIBRIXDATA
    """
    
    return enviar_correo(correo_usuario, asunto, cuerpo_html, cuerpo_texto)

def enviar_codigo_recuperacion(correo_usuario, nombre_usuario, codigo_recuperacion):
    """Envía código para recuperación de contraseña"""
    asunto = "🔑 Recuperación de Contraseña - LIBRIXDATA"
    
    cuerpo_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%); 
                     color: white; padding: 20px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ padding: 30px; background-color: #f9f9f9; border-radius: 0 0 10px 10px; }}
            .codigo {{ font-size: 32px; font-weight: bold; letter-spacing: 10px; 
                      text-align: center; color: #e74c3c; padding: 20px; 
                      background-color: #fde8e8; border-radius: 5px; margin: 20px 0; }}
            .boton {{ display: inline-block; padding: 12px 24px; background-color: #2B76B9; 
                    color: white; text-decoration: none; border-radius: 5px; font-weight: bold; }}
            .advertencia {{ background-color: #fff3cd; border-left: 4px solid #ffc107; 
                          padding: 15px; margin: 20px 0; border-radius: 5px; }}
            .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h2>Recuperación de Contraseña</h2>
                <p>LIBRIXDATA - Sistema de Gestión Bibliotecaria</p>
            </div>
            <div class="content">
                <h3>Hola, {nombre_usuario}</h3>
                <p>Recibimos una solicitud para restablecer la contraseña de tu cuenta. 
                   Para continuar, utiliza el siguiente código:</p>
                
                <div class="codigo">{codigo_recuperacion}</div>
                
                <p style="text-align: center;">
                    <a href="#" class="boton">Restablecer Contraseña</a>
                </p>
                
                <div class="advertencia">
                    <strong>⚠️ Información de seguridad:</strong>
                    <ul>
                        <li>Este código es válido por 15 minutos</li>
                        <li>Si no solicitaste restablecer tu contraseña, ignora este mensaje</li>
                        <li>Tu contraseña actual seguirá siendo válida</li>
                        <li>Nunca compartas tus códigos de verificación</li>
                    </ul>
                </div>
                
                <p>Si el botón no funciona, copia y pega el código en la página de recuperación.</p>
                
                <p>Saludos cordiales,<br>
                <strong>Equipo de Soporte LIBRIXDATA</strong></p>
            </div>
            <div class="footer">
                <p>Este es un mensaje automático, por favor no respondas a este correo.</p>
                <p>© {datetime.now().year} LIBRIXDATA</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    cuerpo_texto = f"""
    Recuperación de Contraseña - LIBRIXDATA
    
    Hola {nombre_usuario},
    
    Recibimos una solicitud para restablecer la contraseña de tu cuenta.
    Tu código de recuperación es: {codigo_recuperacion}
    
    Este código es válido por 15 minutos.
    
    Si no solicitaste restablecer tu contraseña, ignora este mensaje.
    Tu contraseña actual seguirá siendo válida.
    
    Saludos,
    Equipo de Soporte LIBRIXDATA
    """
    
    return enviar_correo(correo_usuario, asunto, cuerpo_html, cuerpo_texto)

# ==============================================
# FUNCIONES PARA MANEJAR CÓDIGOS TEMPORALES
# ==============================================

# Diccionario temporal para almacenar códigos (en producción usar Redis o Base de Datos)
codigos_temp_2fa = {}
codigos_recuperacion = {}

def guardar_codigo_2fa(user_id, codigo):
    """Guarda un código 2FA en la BASE DE DATOS (persistente)"""
    try:
        expiracion = datetime.now() + timedelta(minutes=10)
        
        conn = connectionBD()
        cursor = conn.cursor()
        
        # Opción 1: Guardar en la tabla usuarios
        sql = """
            UPDATE usuarios 
            SET codigo_mfa = %s, mfa_expiry = %s 
            WHERE id_usuario = %s
        """
        cursor.execute(sql, (codigo, expiracion, user_id))
        
        # Opción 2: También guardar en tabla codigos_verificacion (recomendado)
        sql_log = """
            INSERT INTO codigos_verificacion 
            (id_usuario, tipo_codigo, codigo, expiracion, usado)
            VALUES (%s, '2FA', %s, %s, 0)
        """
        cursor.execute(sql_log, (user_id, codigo, expiracion))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"✅ Código MFA guardado en BD para usuario {user_id}: {codigo}")
        return True
        
    except Exception as e:
        print(f"❌ Error al guardar código MFA en BD: {e}")
        return False

def validar_codigo_2fa(user_id, codigo_ingresado):
    """Valida un código 2FA desde la BASE DE DATOS"""
    try:
        conn = connectionBD()
        cursor = conn.cursor(dictionary=True)
        
        # Opción 1: Validar desde tabla usuarios
        sql = """
            SELECT codigo_mfa, mfa_expiry 
            FROM usuarios 
            WHERE id_usuario = %s 
            AND codigo_mfa IS NOT NULL
        """
        cursor.execute(sql, (user_id,))
        resultado = cursor.fetchone()
        
        if not resultado:
            print(f"❌ No hay código MFA para usuario {user_id}")
            conn.close()
            return False
        
        # Convertir a strings y limpiar espacios
        codigo_bd = str(resultado['codigo_mfa']).strip() if resultado['codigo_mfa'] else ""
        codigo_ingresado_clean = str(codigo_ingresado).strip()
        
        # Verificar expiración
        if resultado['mfa_expiry'] and datetime.now() > resultado['mfa_expiry']:
            print(f"❌ Código MFA expirado para usuario {user_id}")
            # Limpiar código expirado
            cursor.execute("UPDATE usuarios SET codigo_mfa = NULL, mfa_expiry = NULL WHERE id_usuario = %s", (user_id,))
            conn.commit()
            conn.close()
            return False
        
        # Verificar coincidencia
        if codigo_bd == codigo_ingresado_clean:
            print(f"✅ Código MFA válido para usuario {user_id}")
            # Limpiar código usado
            cursor.execute("UPDATE usuarios SET codigo_mfa = NULL, mfa_expiry = NULL WHERE id_usuario = %s", (user_id,))
            conn.commit()
            conn.close()
            return True
        else:
            print(f"❌ Código incorrecto: BD={codigo_bd}, Ingresado={codigo_ingresado_clean}")
            conn.close()
            return False
            
    except Exception as e:
        print(f"❌ Error al validar código MFA: {e}")
        return False

def guardar_codigo_recuperacion(email, codigo):
    """Guarda un código de recuperación"""
    expiracion = datetime.now() + timedelta(minutes=15)
    codigos_recuperacion[email] = {
        'codigo': codigo,
        'expiracion': expiracion,
        'usado': False
    }
    return True

def validar_codigo_recuperacion(email, codigo_ingresado):
    """Valida un código de recuperación"""
    if email not in codigos_recuperacion:
        return False
    
    datos_codigo = codigos_recuperacion[email]
    
    # Verificar expiración
    if datetime.now() > datos_codigo['expiracion']:
        del codigos_recuperacion[email]
        return False
    
    # Verificar si ya fue usado
    if datos_codigo['usado']:
        del codigos_recuperacion[email]
        return False
    
    # Verificar código
    if datos_codigo['codigo'] == codigo_ingresado:
        datos_codigo['usado'] = True
        return True
    
    return False

# ==============================================
# PRUEBA DE ENVÍO (Puedes eliminar esta función después)
# ==============================================

def prueba_envio_correo():
    """Función para probar el envío de correos"""
    print("🧪 Probando envío de correo...")
    
    # Reemplaza con tu correo real para probar
    correo_prueba = "tu-correo-para-pruebas@gmail.com"
    
    # Prueba 1: Código 2FA
    codigo_2fa = generar_codigo_6_digitos()
    resultado = enviar_codigo_2fa(
        correo_prueba,
        "Usuario de Prueba",
        codigo_2fa
    )
    
    if resultado:
        print(f"✅ Correo 2FA enviado. Código: {codigo_2fa}")
    else:
        print("❌ Error al enviar correo 2FA")
    
    # Prueba 2: Recuperación
    codigo_rec = generar_codigo_verificacion()
    resultado = enviar_codigo_recuperacion(
        correo_prueba,
        "Usuario de Prueba",
        codigo_rec
    )
    
    if resultado:
        print(f"✅ Correo recuperación enviado. Código: {codigo_rec}")
    else:
        print("❌ Error al enviar correo recuperación")
    
    return resultado

if __name__ == "__main__":
    # Ejecutar prueba solo si se ejecuta directamente
    print("⚠️  Recuerda configurar GMAIL_USER y GMAIL_APP_PASSWORD en el código")
    respuesta = input("¿Quieres probar el envío de correos? (s/N): ")
    if respuesta.lower() == 's':
        prueba_envio_correo()
