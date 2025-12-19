
# funciones_usuarios.py
from conexion.conexionBD import connectionBD
from werkzeug.security import generate_password_hash
import re


# ============================
#  ROLES
# ============================
def obtener_rolesBD():
    conn = connectionBD()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT id_rol, nombre FROM roles ORDER BY id_rol ASC")
    roles = cursor.fetchall()

    cursor.close()
    conn.close()

    # Normalizar clave
    return [
        {"id_rol": r["id_rol"], "nombre_rol": r["nombre"]}
        for r in roles
    ]


# ============================
# LISTA DE USUARIOS
# ============================
def obtener_usuariosBD():
    conn = connectionBD()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            u.id_usuario,
            u.cedula,
            u.nombres,
            u.apellidos,
            u.correo,
            u.estado_civil,
            u.genero,
            r.nombre AS nombre_rol
        FROM usuarios u
        INNER JOIN roles r ON u.id_rol = r.id_rol
        ORDER BY u.id_usuario ASC
    """)

    usuarios = cursor.fetchall()
    conn.close()
    return usuarios



# ============================
# OBTENER USUARIO POR ID  <-- ESTA FALTABA
# ============================
def obtener_usuarioBD(id_usuario):
    conn = connectionBD()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            id_usuario,
            cedula,
            nombres,
            apellidos,
            correo,
            estado_civil,
            genero,
            id_rol
        FROM usuarios
        WHERE id_usuario = %s
    """, (id_usuario,))

    usuario = cursor.fetchone()
    cursor.close()
    conn.close()

    return usuario




def crear_usuarioBD(form):
    conn = connectionBD()
    cursor = conn.cursor(dictionary=True)

    # --- VALIDACIÓN DE CÉDULA (10 dígitos numéricos) ---
    cedula = form['cedula'].strip()
    if not re.fullmatch(r'\d{10}', cedula):
        conn.close()
        return "CEDULA_INVALIDA"

    # --- VALIDACIÓN DE NOMBRES Y APELLIDOS ---
    nombres = form['nombres'].strip()
    apellidos = form['apellidos'].strip()
    
    # Solo letras y espacios, mínimo 3 caracteres
    if not re.fullmatch(r'^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]{3,}$', nombres):
        conn.close()
        return "NOMBRES_INVALIDOS"
    
    if not re.fullmatch(r'^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]{3,}$', apellidos):
        conn.close()
        return "APELLIDOS_INVALIDOS"

    # --- VALIDACIÓN DE CORREO ELECTRÓNICO ---
    correo = form['correo'].strip()
    if not re.fullmatch(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', correo):
        conn.close()
        return "CORREO_INVALIDO"

    # --- VALIDACIÓN DE CONTRASEÑA ---
    password = form['contrasena']
    if (
        len(password) < 12 or
        not re.search(r'[A-Z]', password) or
        not re.search(r'\d', password) or
        not re.search(r'[^A-Za-z0-9]', password)
    ):
        conn.close()
        return "PASSWORD_INVALIDA"

    # --- VERIFICAR DUPLICADOS ---
    cursor.execute("SELECT cedula FROM usuarios WHERE cedula=%s", (cedula,))
    if cursor.fetchone():
        conn.close()
        return "CEDULA_DUPLICADA"

    cursor.execute("SELECT correo FROM usuarios WHERE correo=%s", (correo,))
    if cursor.fetchone():
        conn.close()
        return "CORREO_DUPLICADO"

    # --- INSERTAR USUARIO ---
    cursor = conn.cursor()
    sql = """
    INSERT INTO usuarios
    (cedula, nombres, apellidos, correo, estado_civil, genero, id_rol, contrasena_hash)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    cursor.execute(sql, (
        cedula,
        nombres,
        apellidos,
        correo,
        form['estado_civil'],
        form['genero'],
        form['id_rol'],
        generate_password_hash(password)
    ))
    
    conn.commit()
    
    # Obtener el ID del usuario insertado
    user_id = cursor.lastrowid
    
    conn.close()
    
    # Registrar log del nuevo usuario (si existe la función)
    try:
        from controllers.funciones_logs_logicos import registrar_log_logico
        registrar_log_logico(
            user_id,
            correo,
            'USUARIO_CREADO',
            f'Usuario {nombres} {apellidos} creado por administrador'
        )
    except:
        pass  # Si no existe la función, continuar
    
    return "OK"

    # ============================
    # VALIDAR CEDULA
    # ============================
    if not re.fullmatch(r'\d{10}', form['cedula']):
        conn.close()
        return "CEDULA_INVALIDA"

    # ============================
    # VALIDAR CONTRASENA
    # ============================
    password = form['contrasena']
    if (
        len(password) < 12 or
        not re.search(r'[A-Z]', password) or
        not re.search(r'\d', password) or
        not re.search(r'[^A-Za-z0-9]', password)
    ):
        conn.close()
        return "PASSWORD_INVALIDA"

    # ============================
    # VERIFICAR DUPLICADOS
    # ============================
    cursor.execute("SELECT cedula FROM usuarios WHERE cedula=%s", (form['cedula'],))
    if cursor.fetchone():
        conn.close()
        return "CEDULA_DUPLICADA"

    cursor.execute("SELECT correo FROM usuarios WHERE correo=%s", (form['correo'],))
    if cursor.fetchone():
        conn.close()
        return "CORREO_DUPLICADO"

    cursor = conn.cursor()

    sql = """
        INSERT INTO usuarios
        (cedula, nombres, apellidos, correo,
         estado_civil, genero, id_rol, contrasena_hash)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """

    cursor.execute(sql, (
        form['cedula'],
        form['nombres'],
        form['apellidos'],
        form['correo'],
        form['estado_civil'],
        form['genero'],
        form['id_rol'],
        generate_password_hash(password)
    ))

    conn.commit()
    conn.close()
    return "OK"




# ============================
#  ACTUALIZAR USUARIO CON VALIDACIONES
# ============================
def actualizar_usuarioBD(id_usuario, data, nueva_contrasena=None):
    """Actualiza un usuario con validaciones completas"""
    
    # --- VALIDACIÓN DE CÉDULA (10 dígitos numéricos) ---
    cedula = data.get('cedula', '').strip()
    if not re.fullmatch(r'\d{10}', cedula):
        return "CEDULA_INVALIDA"

    # --- VALIDACIÓN DE NOMBRES Y APELLIDOS ---
    nombres = data.get('nombres', '').strip()
    apellidos = data.get('apellidos', '').strip()
    
    if not re.fullmatch(r'^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]{3,}$', nombres):
        return "NOMBRES_INVALIDOS"
    
    if not re.fullmatch(r'^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]{3,}$', apellidos):
        return "APELLIDOS_INVALIDOS"

    # --- VALIDACIÓN DE CORREO ELECTRÓNICO ---
    correo = data.get('correo', '').strip()
    if not re.fullmatch(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', correo):
        return "CORREO_INVALIDO"

    # --- VALIDACIÓN DE CONTRASEÑA (si se proporciona) ---
    if nueva_contrasena:
        if (len(nueva_contrasena) < 12 or
            not re.search(r'[A-Z]', nueva_contrasena) or
            not re.search(r'\d', nueva_contrasena) or
            not re.search(r'[^A-Za-z0-9]', nueva_contrasena)):
            return "PASSWORD_INVALIDA"

    try:
        conexion = connectionBD()
        cursor = conexion.cursor(dictionary=True)
        
        # --- VERIFICAR DUPLICADOS (excluyendo el usuario actual) ---
        cursor.execute("""
            SELECT cedula FROM usuarios 
            WHERE cedula = %s AND id_usuario != %s
        """, (cedula, id_usuario))
        if cursor.fetchone():
            conexion.close()
            return "CEDULA_DUPLICADA"

        cursor.execute("""
            SELECT correo FROM usuarios 
            WHERE correo = %s AND id_usuario != %s
        """, (correo, id_usuario))
        if cursor.fetchone():
            conexion.close()
            return "CORREO_DUPLICADO"
        
        # --- REALIZAR UPDATE ---
        cursor = conexion.cursor()
        
        if nueva_contrasena:
            contrasena_hash = generate_password_hash(nueva_contrasena)
            query = """
                UPDATE usuarios 
                SET cedula = %s,
                    nombres = %s,
                    apellidos = %s,
                    correo = %s,
                    id_rol = %s,
                    contrasena_hash = %s
                WHERE id_usuario = %s
            """
            valores = (
                cedula,
                nombres,
                apellidos,
                correo,
                data.get('id_rol'),
                contrasena_hash,
                id_usuario
            )
        else:
            query = """
                UPDATE usuarios 
                SET cedula = %s,
                    nombres = %s,
                    apellidos = %s,
                    correo = %s,
                    id_rol = %s
                WHERE id_usuario = %s
            """
            valores = (
                cedula,
                nombres,
                apellidos,
                correo,
                data.get('id_rol'),
                id_usuario
            )

        cursor.execute(query, valores)
        conexion.commit()
        filas_afectadas = cursor.rowcount
        
        cursor.close()
        conexion.close()
        
        # Registrar log
        try:
            from controllers.funciones_logs_logicos import registrar_log_logico
            registrar_log_logico(
                id_usuario,
                correo,
                'USUARIO_ACTUALIZADO',
                f'Usuario {nombres} {apellidos} actualizado'
            )
        except:
            pass
        
        return "OK" if filas_afectadas > 0 else "NO_ACTUALIZADO"
        
    except Exception as e:
        print(f"Error en actualizar_usuarioBD: {e}")
        return f"ERROR_SERVIDOR: {str(e)}"


# ============================
#  ELIMINAR USUARIO
# ============================
def eliminar_usuarioBD(id):
    conn = connectionBD()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usuarios WHERE id_usuario=%s", (id,))
    conn.commit()
    conn.close()

