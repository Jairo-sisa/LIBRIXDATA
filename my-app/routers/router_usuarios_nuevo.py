
# router_usuarios_nuevo.py
from app import app
from flask import render_template, request, redirect, url_for, flash, session
from controllers.funciones_usuarios import (
    obtener_usuariosBD, obtener_rolesBD, crear_usuarioBD,
    obtener_usuarioBD, actualizar_usuarioBD, eliminar_usuarioBD
)
from controllers.funciones_permisos import require_rol

# IMPORTAR ESTO OBLIGATORIO
from controllers.funciones_login import dataLoginSesion

from app import app
from flask import render_template, request, redirect, url_for, flash, session
from controllers.funciones_usuarios import (
    obtener_usuariosBD, obtener_rolesBD, crear_usuarioBD,
    obtener_usuarioBD, actualizar_usuarioBD, eliminar_usuarioBD
)
from controllers.funciones_permisos import require_rol


# ============================
# LISTA DE USUARIOS
# ============================
@app.route('/usuarios', methods=['GET'])
@require_rol([1])
def lista_usuarios():
    return render_template(
        'public/usuarios_nuevos/lista_usuarios.html',
        usuarios=obtener_usuariosBD(),
        dataLogin={'rol': session.get('rol')}
    )


# ============================
# CREAR USUARIO
# ============================
@app.route('/usuarios/crear', methods=['GET','POST'])
def crear_usuario():
    if 'conectado' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        resultado = crear_usuarioBD(request.form)

        if resultado == "CEDULA_INVALIDA":
            flash("La cédula debe tener exactamente 10 dígitos numéricos", "error")
            return redirect(url_for('crear_usuario'))

        if resultado == "PASSWORD_INVALIDA":
            flash("La contraseña no cumple los requisitos de seguridad", "error")
            return redirect(url_for('crear_usuario'))

        if resultado == "CEDULA_DUPLICADA":
            flash("La cédula ya existe", "error")
            return redirect(url_for('crear_usuario'))

        if resultado == "CORREO_DUPLICADO":
            flash("El correo ya existe", "error")
            return redirect(url_for('crear_usuario'))

        flash("Usuario creado correctamente", "success")
        return redirect(url_for('lista_usuarios'))

    roles = obtener_rolesBD()
    return render_template(
        'public/usuarios_nuevos/crear_usuario.html',
        roles=roles,
        dataLogin=dataLoginSesion()
    )

# ============================
# EDITAR USUARIO
# ============================
@app.route('/usuarios/editar/<int:id>', methods=['GET','POST'])
@require_rol([1])
def editar_usuario(id):
    usuario = obtener_usuarioBD(id)

    if request.method == 'POST':
        nueva_contra = request.form.get('nueva_contrasena')
        actualizar_usuarioBD(id, request.form, nueva_contra)
        flash("Usuario actualizado correctamente", "success")
        return redirect(url_for('lista_usuarios'))


    roles = obtener_rolesBD()

    return render_template(
        'public/usuarios_nuevos/editar_usuario.html',
        usuario=usuario,
        roles=roles,
        dataLogin={'rol': session.get('rol')}
    )


# ============================
# ELIMINAR USUARIO
# ============================
@app.route('/usuarios/eliminar/<int:id>')
@require_rol([1])
def eliminar_usuario(id):
    eliminar_usuarioBD(id)
    flash("Usuario eliminado", "success")
    return redirect(url_for('lista_usuarios'))


