
# router_sensores.py
from app import app
from flask import render_template, request, redirect, url_for, flash, session
from controllers.funciones_sensores import lista_sensoresBD, crear_sensorBD, obtener_sensorBD, actualizar_sensorBD, eliminar_sensorBD
from controllers.funciones_permisos import require_login, require_rol

@app.route('/sensores', methods=['GET'])
@require_rol([1])  # solo admin
def lista_sensores():
    return render_template('public/sensores/lista_sensores.html', sensores=lista_sensoresBD(), dataLogin={'rol': session.get('rol')})

@app.route('/sensores/crear', methods=['GET','POST'])
@require_rol([1])
def crear_sensor():
    if request.method == 'POST':
        crear_sensorBD(request.form['nombre'], request.form['tipo'], request.form.get('ubicacion',''), request.form.get('descripcion',''))
        flash('Sensor creado','success')
        return redirect(url_for('lista_sensores'))
    return render_template('public/sensores/crear_sensor.html', dataLogin={'rol': session.get('rol')})

@app.route('/sensores/eliminar/<int:id>', methods=['GET'])
@require_rol([1])
def eliminar_sensor(id):
    eliminar_sensorBD(id)
    flash('Sensor eliminado','success')
    return redirect(url_for('lista_sensores'))


@app.route('/sensores/editar/<int:id>', methods=['GET','POST'])
@require_rol([1])
def editar_sensor(id):
    if request.method == 'POST':
        actualizar_sensorBD(
            id,
            request.form['nombre'],
            request.form['tipo'],
            request.form.get('ubicacion',''),
            request.form.get('descripcion','')
        )
        flash('Sensor actualizado','success')
        return redirect(url_for('lista_sensores'))

    sensor = obtener_sensorBD(id)
    return render_template(
        'public/sensores/editar_sensor.html',
        sensor=sensor,
        dataLogin={'rol': session.get('rol')}
    )
