"""
Rutas de autenticación
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import User, db
from utils.helpers import registrar_log
from werkzeug.security import check_password_hash
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de inicio de sesión"""
    if current_user.is_authenticated:
        # Redirigir según rol
        if current_user.rol == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.rol == 'operario':
            return redirect(url_for('operator.dashboard'))
        elif current_user.rol == 'kiosko':
            return redirect(url_for('kiosk.index'))
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        password = request.form.get('password')
        
        if not usuario or not password:
            flash('Por favor, complete todos los campos.', 'error')
            return render_template('auth/login.html')
        
        user = User.query.filter_by(usuario=usuario).first()
        
        if user and user.check_password(password) and user.activo:
            login_user(user, remember=True)
            user.ultimo_acceso = datetime.utcnow()
            db.session.commit()
            
            registrar_log(user.id, 'LOGIN', f'Usuario {user.usuario} inició sesión', request.remote_addr)
            
            # Redirigir según rol
            if user.rol == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user.rol == 'operario':
                return redirect(url_for('operator.dashboard'))
            elif user.rol == 'kiosko':
                return redirect(url_for('kiosk.index'))
            return redirect(url_for('index'))
        else:
            flash('Usuario o contraseña incorrectos, o usuario inactivo.', 'error')
    
    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    """Cerrar sesión"""
    usuario_id = current_user.id
    usuario_nombre = current_user.usuario
    logout_user()
    registrar_log(usuario_id, 'LOGOUT', f'Usuario {usuario_nombre} cerró sesión', request.remote_addr)
    flash('Sesión cerrada correctamente.', 'info')
    return redirect(url_for('auth.login'))

