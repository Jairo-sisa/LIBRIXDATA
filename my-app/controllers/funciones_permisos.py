
# controllers/funciones_permisos.py
from flask import session, redirect, url_for, flash, g
from functools import wraps

def require_login(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'conectado' not in session:
            flash('Primero debes iniciar sesión.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def require_rol(allowed_roles):
    """
    Decorador para restringir acceso por rol
    allowed_roles: lista de id_rol permitidos
    """
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if 'conectado' not in session:
                flash('Primero debes iniciar sesión.', 'error')
                return redirect(url_for('login'))
            
            rol = session.get('rol')
            if rol not in allowed_roles:
                flash('No tienes permisos para acceder a esta página.', 'error')
                return redirect(url_for('home'))
            
            return f(*args, **kwargs)
        return wrapped
    return decorator

def obtener_permisos_por_rol(rol_id):
    """
    Devuelve los permisos específicos para cada rol
    """
    permisos = {
        1: {  # ADMINISTRADOR
            'libros': {'ver': True, 'crear': True, 'editar': True, 'eliminar': True},
            'prestamos': {'ver': True, 'crear': True, 'editar': True, 'eliminar': True},
            'sensores': {'ver': True, 'crear': True, 'editar': True, 'eliminar': True},
            'usuarios': {'ver': True, 'crear': True, 'editar': True, 'eliminar': True},
            'perfil': {'ver': True, 'editar': True},
            'logs': {'ver': True}
        },
        2: {  # CAJERO
            'libros': {'ver': True, 'crear': True, 'editar': False, 'eliminar': False},
            'prestamos': {'ver': True, 'crear': True, 'editar': False, 'eliminar': False},
            'sensores': {'ver': False, 'crear': False, 'editar': False, 'eliminar': False},
            'usuarios': {'ver': False, 'crear': False, 'editar': False, 'eliminar': False},
            'perfil': {'ver': True, 'editar': True},
            'logs': {'ver': False}
        },
        3: {  # SECRETARIO
            'libros': {'ver': True, 'crear': True, 'editar': False, 'eliminar': False},
            'prestamos': {'ver': True, 'crear': True, 'editar': False, 'eliminar': False},
            'sensores': {'ver': False, 'crear': False, 'editar': False, 'eliminar': False},
            'usuarios': {'ver': False, 'crear': False, 'editar': False, 'eliminar': False},
            'perfil': {'ver': True, 'editar': True},
            'logs': {'ver': False}
        },
        4: {  # CLIENTE (antes Estudiante)
            'libros': {'ver': True, 'crear': False, 'editar': False, 'eliminar': False},
            'prestamos': {'ver': True, 'crear': False, 'editar': False, 'eliminar': False},
            'sensores': {'ver': False, 'crear': False, 'editar': False, 'eliminar': False},
            'usuarios': {'ver': False, 'crear': False, 'editar': False, 'eliminar': False},
            'perfil': {'ver': True, 'editar': False},
            'logs': {'ver': False}
        },
        5: {  # SERVICIO TÉCNICO (TI)
            'libros': {'ver': False, 'crear': False, 'editar': False, 'eliminar': False},
            'prestamos': {'ver': False, 'crear': False, 'editar': False, 'eliminar': False},
            'sensores': {'ver': True, 'crear': True, 'editar': True, 'eliminar': True},
            'usuarios': {'ver': False, 'crear': False, 'editar': False, 'eliminar': False},
            'perfil': {'ver': True, 'editar': True},
            'logs': {'ver': False}
        }
    }
    return permisos.get(rol_id, {})
