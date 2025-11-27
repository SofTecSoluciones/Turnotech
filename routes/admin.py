"""
Rutas del módulo Administrador
"""
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from models import User, Turno, Motivo, Log, Configuracion, db
from datetime import datetime, timedelta
from utils.decorators import admin_required
from utils.helpers import registrar_log, obtener_estadisticas_dia, formatear_tiempo
from utils.reports import generar_reporte_excel, generar_reporte_pdf
from werkzeug.security import generate_password_hash

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Panel principal del administrador"""
    # Estadísticas generales
    hoy = datetime.now().date()
    estadisticas_hoy = obtener_estadisticas_dia(hoy)
    
    # Turnos por hora (últimas 24 horas)
    turnos_por_hora = []
    for i in range(24):
        hora_inicio = datetime.now().replace(hour=i, minute=0, second=0, microsecond=0)
        hora_fin = hora_inicio + timedelta(hours=1)
        count = Turno.query.filter(
            Turno.hora_creacion >= hora_inicio,
            Turno.hora_creacion < hora_fin
        ).count()
        turnos_por_hora.append({'hora': i, 'cantidad': count})
    
    # Usuarios activos
    usuarios_activos = User.query.filter_by(activo=True).count()
    usuarios_total = User.query.count()
    
    # Turnos pendientes
    turnos_pendientes = Turno.query.filter_by(estado='EN ESPERA').count()
    
    return render_template('admin/dashboard.html',
                         estadisticas=estadisticas_hoy,
                         turnos_por_hora=turnos_por_hora,
                         usuarios_activos=usuarios_activos,
                         usuarios_total=usuarios_total,
                         turnos_pendientes=turnos_pendientes)

# ========== GESTIÓN DE USUARIOS ==========

@admin_bp.route('/usuarios')
@login_required
@admin_required
def usuarios():
    """Lista de usuarios"""
    usuarios = User.query.all()
    return render_template('admin/usuarios.html', usuarios=usuarios)

@admin_bp.route('/usuarios/nuevo', methods=['GET', 'POST'])
@login_required
@admin_required
def nuevo_usuario():
    """Crear nuevo usuario"""
    if request.method == 'POST':
        try:
            nombre = request.form.get('nombre')
            usuario = request.form.get('usuario')
            password = request.form.get('password')
            rol = request.form.get('rol')
            activo = request.form.get('activo') == 'on'
            
            if not all([nombre, usuario, password, rol]):
                flash('Todos los campos son obligatorios', 'error')
                return render_template('admin/usuario_form.html')
            
            if User.query.filter_by(usuario=usuario).first():
                flash('El usuario ya existe', 'error')
                return render_template('admin/usuario_form.html')
            
            nuevo_usuario = User(
                nombre=nombre,
                usuario=usuario,
                password=generate_password_hash(password),
                rol=rol,
                activo=activo
            )
            
            db.session.add(nuevo_usuario)
            db.session.commit()
            
            registrar_log(current_user.id, 'CREAR_USUARIO', f'Usuario {usuario} creado', request.remote_addr)
            flash('Usuario creado correctamente', 'success')
            return redirect(url_for('admin.usuarios'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear usuario: {str(e)}', 'error')
    
    return render_template('admin/usuario_form.html')

@admin_bp.route('/usuarios/editar/<int:user_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_usuario(user_id):
    """Editar usuario"""
    usuario = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        try:
            usuario.nombre = request.form.get('nombre')
            usuario.usuario = request.form.get('usuario')
            usuario.rol = request.form.get('rol')
            usuario.activo = request.form.get('activo') == 'on'
            
            password = request.form.get('password')
            if password:
                usuario.password = generate_password_hash(password)
            
            db.session.commit()
            
            registrar_log(current_user.id, 'EDITAR_USUARIO', f'Usuario {usuario.usuario} editado', request.remote_addr)
            flash('Usuario actualizado correctamente', 'success')
            return redirect(url_for('admin.usuarios'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar usuario: {str(e)}', 'error')
    
    return render_template('admin/usuario_form.html', usuario=usuario)

@admin_bp.route('/usuarios/eliminar/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def eliminar_usuario(user_id):
    """Eliminar usuario"""
    try:
        usuario = User.query.get_or_404(user_id)
        if usuario.id == current_user.id:
            return jsonify({'success': False, 'message': 'No puedes eliminar tu propio usuario'}), 400
        
        db.session.delete(usuario)
        db.session.commit()
        
        registrar_log(current_user.id, 'ELIMINAR_USUARIO', f'Usuario {usuario.usuario} eliminado', request.remote_addr)
        return jsonify({'success': True, 'message': 'Usuario eliminado correctamente'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

# ========== GESTIÓN DE MOTIVOS ==========

@admin_bp.route('/motivos')
@login_required
@admin_required
def motivos():
    """Lista de motivos"""
    motivos = Motivo.query.all()
    return render_template('admin/motivos.html', motivos=motivos)

@admin_bp.route('/motivos/nuevo', methods=['GET', 'POST'])
@login_required
@admin_required
def nuevo_motivo():
    """Crear nuevo motivo"""
    if request.method == 'POST':
        try:
            motivo = Motivo(
                nombre=request.form.get('nombre'),
                descripcion=request.form.get('descripcion'),
                activo=request.form.get('activo') == 'on'
            )
            
            db.session.add(motivo)
            db.session.commit()
            
            registrar_log(current_user.id, 'CREAR_MOTIVO', f'Motivo {motivo.nombre} creado', request.remote_addr)
            flash('Motivo creado correctamente', 'success')
            return redirect(url_for('admin.motivos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear motivo: {str(e)}', 'error')
    
    return render_template('admin/motivo_form.html')

@admin_bp.route('/motivos/editar/<int:motivo_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_motivo(motivo_id):
    """Editar motivo"""
    motivo = Motivo.query.get_or_404(motivo_id)
    
    if request.method == 'POST':
        try:
            motivo.nombre = request.form.get('nombre')
            motivo.descripcion = request.form.get('descripcion')
            motivo.activo = request.form.get('activo') == 'on'
            
            db.session.commit()
            
            registrar_log(current_user.id, 'EDITAR_MOTIVO', f'Motivo {motivo.nombre} editado', request.remote_addr)
            flash('Motivo actualizado correctamente', 'success')
            return redirect(url_for('admin.motivos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar motivo: {str(e)}', 'error')
    
    return render_template('admin/motivo_form.html', motivo=motivo)

# ========== REPORTES ==========

@admin_bp.route('/reportes')
@login_required
@admin_required
def reportes():
    """Página de reportes"""
    return render_template('admin/reportes.html')

@admin_bp.route('/reportes/generar', methods=['POST'])
@login_required
@admin_required
def generar_reporte():
    """Generar reporte"""
    try:
        tipo = request.form.get('tipo')  # excel o pdf
        fecha_inicio = request.form.get('fecha_inicio')
        fecha_fin = request.form.get('fecha_fin')
        
        # Construir query
        query = Turno.query
        
        if fecha_inicio:
            fecha_inicio_obj = datetime.strptime(fecha_inicio, '%Y-%m-%d')
            query = query.filter(Turno.hora_creacion >= fecha_inicio_obj)
        
        if fecha_fin:
            fecha_fin_obj = datetime.strptime(fecha_fin, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(Turno.hora_creacion < fecha_fin_obj)
        
        turnos = query.order_by(Turno.hora_creacion.desc()).all()
        
        if tipo == 'excel':
            return generar_reporte_excel(turnos, 
                                        datetime.strptime(fecha_inicio, '%Y-%m-%d') if fecha_inicio else None,
                                        datetime.strptime(fecha_fin, '%Y-%m-%d') if fecha_fin else None)
        elif tipo == 'pdf':
            return generar_reporte_pdf(turnos,
                                     datetime.strptime(fecha_inicio, '%Y-%m-%d') if fecha_inicio else None,
                                     datetime.strptime(fecha_fin, '%Y-%m-%d') if fecha_fin else None)
        else:
            flash('Tipo de reporte inválido', 'error')
            return redirect(url_for('admin.reportes'))
    except Exception as e:
        flash(f'Error al generar reporte: {str(e)}', 'error')
        return redirect(url_for('admin.reportes'))

# ========== LOGS ==========

@admin_bp.route('/logs')
@login_required
@admin_required
def logs():
    """Ver logs del sistema"""
    page = request.args.get('page', 1, type=int)
    logs = Log.query.order_by(Log.fecha.desc()).paginate(page=page, per_page=50, error_out=False)
    return render_template('admin/logs.html', logs=logs)

