
# my-app/routers/router_prestamos.py - MODIFICADO
from app import app
from flask import render_template, request, redirect, url_for, flash, session
from controllers.funciones_prestamos import lista_prestamosBD, lista_prestamos_por_usuario, crear_prestamoBD, devolver_prestamoBD
from controllers.funciones_libros import lista_librosBD
from controllers.funciones_usuarios import obtener_usuariosBD
from controllers.funciones_permisos import require_login, require_rol
from controllers.funciones_login import dataLoginSesion

@app.route('/prestamos', methods=['GET'])
@require_rol([1, 2, 3])  # admin, cajero y secretario ven todos
def lista_prestamos():
    return render_template(
        'public/prestamos/lista_prestamos.html',
        prestamos=lista_prestamosBD(),
        dataLogin=dataLoginSesion()
    )

@app.route('/mis-prestamos', methods=['GET'])
@require_login
def mis_prestamos():
    id_usuario = session.get('id')
    return render_template(
        'public/prestamos/mis_prestamos.html',
        prestamos=lista_prestamos_por_usuario(id_usuario),
        dataLogin=dataLoginSesion()
    )

@app.route('/prestamos/crear', methods=['GET','POST'])
@require_rol([1, 2, 3])  # admin, cajero, secretario pueden crear
def crear_prestamo():
    if request.method == 'POST':
        # Si es admin/cajero/secretario, selecciona usuario del formulario
        if session.get('rol') in [1, 2, 3]:
            id_usuario = request.form.get('id_usuario')
        else:
            # Si es cliente, usa su propio ID
            id_usuario = session.get('id')
        
        id_libro = request.form['id_libro']
        fecha_devolucion = request.form.get('fecha_devolucion', None)
        
        crear_prestamoBD(id_usuario, id_libro, None, fecha_devolucion)
        flash('Préstamo creado', 'success')
        
        # Redirigir según rol
        if session.get('rol') in [1, 2, 3]:
            return redirect(url_for('lista_prestamos'))
        else:
            return redirect(url_for('mis_prestamos'))
    
    libros = lista_librosBD()
    usuarios = obtener_usuariosBD()  # Obtener todos los usuarios
    
    return render_template(
        'public/prestamos/crear_prestamo.html',
        libros=libros,
        usuarios=usuarios,
        dataLogin=dataLoginSesion()
    )

@app.route('/prestamos/devolver/<int:id>', methods=['GET'])
@require_rol([1, 2, 3, 4])  # Todos pueden devolver (incluye cliente)
def devolver_prestamo(id):
    devolver_prestamoBD(id)
    flash('Préstamo devuelto', 'success')
    
    # Redirigir según el rol
    if session.get('rol') in [1, 2, 3]:
        return redirect(url_for('lista_prestamos'))
    else:
        return redirect(url_for('mis_prestamos'))
# ============================
# FIN DEL ARCHIVO
# ============================