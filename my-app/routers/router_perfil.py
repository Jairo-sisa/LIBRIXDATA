# my-app/routers/router_perfil.py
from app import app
from flask import render_template, request, redirect, url_for, flash, session
from controllers.funciones_login import info_perfil_session, procesar_update_perfil, dataLoginSesion
from controllers.funciones_home import lista_areasBD
from controllers.funciones_usuarios import obtener_rolesBD
from controllers.funciones_permisos import require_login
from controllers.funciones_libros import lista_librosBD
from controllers.funciones_prestamos import lista_prestamos_por_usuario
from controllers.funciones_sensores import lista_sensoresBD

@app.route('/mi-perfil')
@require_login
def ver_perfil():
    user_id = session.get('id')
    user_data = info_perfil_session(user_id)
    
    if not user_data:
        flash('Error al cargar datos del perfil', 'error')
        return redirect(url_for('home'))
    
    # Obtener datos según el rol
    datos_extra = {}
    
    # Si es admin, cajero, secretario o cliente, mostrar libros y préstamos
    if session.get('rol') in [1, 2, 3, 4]:
        datos_extra['total_libros'] = len(lista_librosBD())
        datos_extra['prestamos_activos'] = len([p for p in lista_prestamos_por_usuario(user_id) if p['estado'] == 'PRESTADO'])
    
    # Si es admin o servicio técnico, mostrar sensores
    if session.get('rol') in [1, 5]:
        datos_extra['total_sensores'] = len(lista_sensoresBD())
    
    # Si es admin, mostrar usuarios
    if session.get('rol') == 1:
        from controllers.funciones_usuarios import obtener_usuariosBD
        datos_extra['total_usuarios'] = len(obtener_usuariosBD())
    
    # Obtener nombre del rol
    roles = obtener_rolesBD()
    nombre_rol = next((r['nombre_rol'] for r in roles if r['id_rol'] == session.get('rol')), 'Usuario')
    
    # Obtener nombre del área
    areas = lista_areasBD()
    nombre_area = next((a['nombre_area'] for a in areas if a['id_area'] == user_data[0].get('id_area')), 'No asignada')
    
    return render_template(
        'public/perfil/perfil.html',
        info_perfil=user_data[0],
        nombre_rol=nombre_rol,
        nombre_area=nombre_area,
        datos_extra=datos_extra,
        dataLogin=dataLoginSesion()
    )

@app.route('/mi-perfil/editar', methods=['GET', 'POST'])
@require_login
def editar_perfil():
    user_id = session.get('id')
    
    if request.method == 'POST':
        data_form = {
            'cedula': request.form.get('cedula'),
            'name': request.form.get('name'),
            'surname': request.form.get('surname'),
            'selectArea': request.form.get('selectArea'),
            'selectRol': request.form.get('selectRol'),
            'new_pass_user': request.form.get('new_pass_user'),
            'pass_actual': request.form.get('pass_actual'),
            'repetir_pass_user': request.form.get('repetir_pass_user')
        }
        
        resultado = procesar_update_perfil(data_form, user_id)
        
        if resultado == 1:
            flash('Perfil actualizado correctamente', 'success')
            return redirect(url_for('ver_perfil'))
        elif resultado == 2:
            flash('Las contraseñas no coinciden', 'error')
        elif resultado == 0:
            flash('Contraseña actual incorrecta', 'error')
        else:
            flash('Error al actualizar perfil', 'error')
    
    user_data = info_perfil_session(user_id)
    areas = lista_areasBD()
    roles = obtener_rolesBD()
    
    return render_template(
        'public/perfil/editar_perfil.html',
        info_perfil=user_data[0],
        areas=areas,
        roles=roles,
        dataLogin=dataLoginSesion()
    )

# ============================
# FIN DEL ARCHIVO
# ============================