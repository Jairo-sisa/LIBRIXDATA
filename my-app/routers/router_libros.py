
# router_libros.py
from app import app
from flask import render_template, request, redirect, url_for, flash, session
from controllers.funciones_libros import lista_librosBD, crear_libroBD, obtener_libroBD, actualizar_libroBD, eliminar_libroBD
from controllers.funciones_permisos import require_login, require_rol

@app.route('/libros', methods=['GET'])
@require_login
def lista_libros():
    return render_template('public/libros/lista_libros.html', libros=lista_librosBD(), dataLogin={'rol': session.get('rol'), 'id': session.get('id')})

@app.route('/libros/crear', methods=['GET','POST'])
@require_rol([1])  # solo admin
def crear_libro():
    if request.method == 'POST':
        crear_libroBD(
           request.form['titulo'],
           request.form.get('autor',''),
           ','.join(request.form.getlist('categoria[]')),
           request.form.get('editorial',''),
           request.form.get('stock',0)
       )

        
        flash('Libro creado correctamente','success')
        return redirect(url_for('lista_libros'))
    return render_template('public/libros/crear_libro.html', dataLogin={'rol': session.get('rol')})



@app.route('/libros/editar/<int:id>', methods=['GET','POST'])
@require_rol([1])
def editar_libro(id):
    if request.method == 'POST':
        categorias = ','.join(request.form.getlist('categoria[]'))

        actualizar_libroBD(
            id,
            request.form['titulo'],
            request.form.get('autor',''),
            categorias,
            request.form.get('editorial',''),
            request.form.get('stock', 0)
        )

        flash('Libro actualizado', 'success')
        return redirect(url_for('lista_libros'))

    libro = obtener_libroBD(id)
    return render_template(
        'public/libros/editar_libro.html',
        libro=libro,
        dataLogin={'rol': session.get('rol')}
    )



@app.route('/libros/eliminar/<int:id>', methods=['GET'])
@require_rol([1])
def eliminar_libro(id):
    eliminar_libroBD(id)
    flash('Libro eliminado','success')
    return redirect(url_for('lista_libros'))



