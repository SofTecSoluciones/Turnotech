"""
Decoradores para control de acceso y permisos
"""
from functools import wraps
from flask import abort, redirect, url_for, flash
from flask_login import current_user

def roles_required(*roles):
    """Decorador para requerir uno o más roles"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))
            if current_user.rol not in roles:
                flash('No tienes permisos para acceder a esta página.', 'error')
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    """Decorador para requerir rol de administrador"""
    return roles_required('admin')(f)

def operario_required(f):
    """Decorador para requerir rol de operario"""
    return roles_required('operario', 'admin')(f)

def kiosko_required(f):
    """Decorador para requerir rol de kiosko"""
    return roles_required('kiosko', 'admin')(f)

