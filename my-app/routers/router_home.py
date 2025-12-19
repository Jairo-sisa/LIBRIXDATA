# my-app/routers/router_home.py - VERSIÓN CORREGIDA
from app import app
from flask import render_template, request, redirect, url_for, flash, session
from controllers.funciones_usuarios import (
    obtener_usuariosBD, obtener_rolesBD, crear_usuarioBD,
    obtener_usuarioBD, actualizar_usuarioBD, eliminar_usuarioBD
)
from controllers.funciones_permisos import require_rol
from controllers.funciones_login import dataLoginSesion  # ✅ YA ESTÁ IMPORTADO


from controllers.funciones_home import (
    lista_usuariosBD,
    lista_areasBD,
    lista_CuentasBD,
    dataReportes,
    lastAccessBD,
    generarReporteExcel,
    crearCuentaBD,
    obtenerCuentaBD,
    actualizarCuentaBD,
    eliminarCuentaBD,
    eliminarUsuario,
    eliminarArea,
    guardarArea,
    actualizarArea
)

# ---
# RUTA PRINCIPAL DEL PANEL
# ---
@app.route('/')
def home():
    # si no hay sesión → login
    if 'conectado' not in session:
        return redirect(url_for('login'))

    # ✅ USAR dataLoginSesion() como en las otras rutas
    dataLogin = dataLoginSesion()

    return render_template(
        'public/base_cpanel.html',
        dataLogin=dataLogin  # ✅ Esto está bien
    )


# ==========================================
# LISTA DE ÁREAS
# ==========================================
@app.route('/lista-de-areas', methods=['GET'])
@require_rol([1])  # Solo admin
def lista_areas():
    return render_template(
        'public/usuarios_nuevos/lista_areas.html',
        areas=lista_areasBD(),
        datalogin=dataLoginSesion()
    )

# ==========================================
# LISTA DE CUENTAS
# ==========================================
@app.route("/lista-de-cuentas", methods=['GET'])
@require_rol([1])  # Solo admin
def lista_cuentas():
    return render_template(
        'public/usuarios_nuevos/lista_cuentas.html',
        cuentas=lista_CuentasBD(),
        datalogin=dataLoginSesion()
    )

# ==========================================
# CREAR CUENTA
# ==========================================
@app.route('/crear-cuenta', methods=['GET', 'POST'])
@require_rol([1])  # Solo admin
def crearCuenta():
    if request.method == 'POST':
        perfiles = request.form.getlist('perfiles_seleccionados')
        perfiles_join = ",".join(perfiles) if perfiles else ""
        perfil_personal = request.form['perfil']
        perfil_final = perfil_personal if perfil_personal.strip() else perfiles_join
        activada = 1 if 'activada' in request.form else 0

        crearCuentaBD(
            request.form['nombre_plataforma'], 
            perfil_final, 
            request.form['duracion'], 
            perfiles_join, 
            activada, 
            request.form['fecha_inicio'], 
            request.form['fecha_fin']
        )

        flash("Cuenta creada correctamente", "success")
        return redirect(url_for('lista_cuentas'))
    
    return render_template(
        'public/usuarios_nuevos/crear_cuenta.html',
        datalogin=dataLoginSesion()
    )

# ==========================================
# EDITAR CUENTA
# ==========================================
@app.route('/editar-cuenta/<int:id>', methods=['GET','POST'])
@require_rol([1])  # Solo admin
def editarCuenta(id):
    if request.method == 'POST':
        perfiles = request.form.getlist('perfiles_seleccionados')
        perfiles_join = ",".join(perfiles) if perfiles else ""
        perfil_personal = request.form['perfil']
        perfil_final = perfil_personal if perfil_personal.strip() else perfiles_join
        activada = 1 if 'activada' in request.form else 0

        actualizarCuentaBD(
            id,
            request.form['nombre_plataforma'], 
            perfil_final,
            request.form['duracion'], 
            perfiles_join,
            activada,
            request.form['fecha_inicio'], 
            request.form['fecha_fin']
        )

        flash("Cuenta actualizada correctamente", "success")
        return redirect(url_for('lista_cuentas'))
    
    cuenta = obtenerCuentaBD(id)
    return render_template(
        'public/usuarios_nuevos/editar_cuenta.html',
        cuenta=cuenta,
        datalogin=dataLoginSesion()
    )

# ==========================================
# BORRAR CUENTA
# ==========================================
@app.route('/borrar-cuenta/<int:id>', methods=['GET'])
@require_rol([1])  # Solo admin
def borrarCuenta(id):
    eliminarCuentaBD(id)
    flash("Cuenta eliminada", "success")
    return redirect(url_for('lista_cuentas'))

# ==========================================
# DESCARGA DE REPORTE EXCEL
# ==========================================
@app.route("/descargar-informe-accessos/", methods=['GET'])
@require_rol([1, 2])  # Admin y Cajero
def reporteBD():
    return generarReporteExcel()

# ==========================================
# REPORTE DE ACCESOS
# ==========================================
@app.route("/reporte-accessos", methods=['GET'])
@require_rol([1, 2])  # Admin y Cajero
def reporteAccess():
    userData = dataLoginSesion()
    return render_template(
        'public/perfil/reportes.html',
        reports=dataReportes(),
        lastAccess=lastAccessBD(userData.get('cedula')),
        datalogin=dataLoginSesion()
    )
# ==========================================