"""
Rutas del módulo Operario
"""
from flask import Blueprint, render_template, request, jsonify, flash
from flask_login import login_required, current_user
from models import Turno, db
from datetime import datetime
from utils.decorators import operario_required
from utils.helpers import obtener_siguiente_turno, registrar_log, formatear_tiempo, obtener_estadisticas_dia

operator_bp = Blueprint('operator', __name__)

@operator_bp.route('/dashboard')
@login_required
@operario_required
def dashboard():
    """Panel de control del operario"""
    # Obtener turno actual en atención
    turno_actual = Turno.query.filter_by(
        estado='EN ATENCIÓN',
        asignado_a=current_user.id
    ).first()
    
    # Obtener turnos en espera (prioritarios primero)
    turnos_prioritarios = Turno.query.filter_by(
        estado='EN ESPERA',
        prioridad=True
    ).order_by(Turno.hora_creacion.asc()).all()
    
    turnos_normales = Turno.query.filter_by(
        estado='EN ESPERA',
        prioridad=False
    ).order_by(Turno.hora_creacion.asc()).all()
    
    # Estadísticas del día
    estadisticas = obtener_estadisticas_dia()
    
    return render_template('operator/dashboard.html',
                         turno_actual=turno_actual,
                         turnos_prioritarios=turnos_prioritarios,
                         turnos_normales=turnos_normales,
                         estadisticas=estadisticas)

@operator_bp.route('/siguiente-turno', methods=['POST'])
@login_required
@operario_required
def siguiente_turno():
    """Llamar al siguiente turno"""
    try:
        turno = obtener_siguiente_turno()
        
        if not turno:
            return jsonify({'success': False, 'message': 'No hay turnos en espera'}), 404
        
        # Finalizar turno actual si existe
        turno_actual = Turno.query.filter_by(
            estado='EN ATENCIÓN',
            asignado_a=current_user.id
        ).first()
        
        if turno_actual:
            turno_actual.estado = 'FINALIZADO'
            turno_actual.hora_fin = datetime.utcnow()
            turno_actual.tiempo_atencion = turno_actual.calcular_tiempo_atencion()
        
        # Asignar nuevo turno
        turno.estado = 'EN ATENCIÓN'
        turno.hora_inicio = datetime.utcnow()
        turno.asignado_a = current_user.id
        turno.tiempo_espera = turno.calcular_tiempo_espera()
        
        db.session.commit()
        
        registrar_log(current_user.id, 'LLAMAR_TURNO', f'Turno {turno.numero_turno} llamado', request.remote_addr)
        
        return jsonify({
            'success': True,
            'turno': {
                'numero': turno.numero_turno,
                'tipo_documento': turno.tipo_documento,
                'documento': turno.documento,
                'motivo': turno.motivo,
                'prioridad': turno.prioridad,
                'hora_creacion': turno.hora_creacion.strftime('%H:%M:%S')
            }
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@operator_bp.route('/adelantar-turno/<int:turno_id>', methods=['POST'])
@login_required
@operario_required
def adelantar_turno(turno_id):
    """Adelantar un turno específico"""
    try:
        turno = Turno.query.get_or_404(turno_id)
        
        if turno.estado != 'EN ESPERA':
            return jsonify({'success': False, 'message': 'El turno no está en espera'}), 400
        
        # Finalizar turno actual si existe
        turno_actual = Turno.query.filter_by(
            estado='EN ATENCIÓN',
            asignado_a=current_user.id
        ).first()
        
        if turno_actual:
            turno_actual.estado = 'FINALIZADO'
            turno_actual.hora_fin = datetime.utcnow()
            turno_actual.tiempo_atencion = turno_actual.calcular_tiempo_atencion()
        
        # Asignar turno adelantado
        turno.estado = 'EN ATENCIÓN'
        turno.hora_inicio = datetime.utcnow()
        turno.asignado_a = current_user.id
        turno.tiempo_espera = turno.calcular_tiempo_espera()
        
        db.session.commit()
        
        registrar_log(current_user.id, 'ADELANTAR_TURNO', f'Turno {turno.numero_turno} adelantado', request.remote_addr)
        
        return jsonify({'success': True, 'message': f'Turno {turno.numero_turno} adelantado'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@operator_bp.route('/finalizar-turno/<int:turno_id>', methods=['POST'])
@login_required
@operario_required
def finalizar_turno(turno_id):
    """Finalizar un turno en atención"""
    try:
        turno = Turno.query.get_or_404(turno_id)
        
        if turno.estado != 'EN ATENCIÓN':
            return jsonify({'success': False, 'message': 'El turno no está en atención'}), 400
        
        if turno.asignado_a != current_user.id:
            return jsonify({'success': False, 'message': 'No tienes permiso para finalizar este turno'}), 403
        
        turno.estado = 'FINALIZADO'
        turno.hora_fin = datetime.utcnow()
        turno.tiempo_atencion = turno.calcular_tiempo_atencion()
        
        db.session.commit()
        
        registrar_log(current_user.id, 'FINALIZAR_TURNO', f'Turno {turno.numero_turno} finalizado', request.remote_addr)
        
        return jsonify({'success': True, 'message': f'Turno {turno.numero_turno} finalizado'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@operator_bp.route('/cancelar-turno/<int:turno_id>', methods=['POST'])
@login_required
@operario_required
def cancelar_turno(turno_id):
    """Cancelar un turno"""
    try:
        turno = Turno.query.get_or_404(turno_id)
        
        if turno.estado in ['FINALIZADO', 'CANCELADO']:
            return jsonify({'success': False, 'message': 'El turno ya está finalizado o cancelado'}), 400
        
        turno.estado = 'CANCELADO'
        if turno.estado == 'EN ATENCIÓN':
            turno.hora_fin = datetime.utcnow()
        
        db.session.commit()
        
        registrar_log(current_user.id, 'CANCELAR_TURNO', f'Turno {turno.numero_turno} cancelado', request.remote_addr)
        
        return jsonify({'success': True, 'message': f'Turno {turno.numero_turno} cancelado'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@operator_bp.route('/estadisticas')
@login_required
@operario_required
def estadisticas():
    """Obtener estadísticas del día"""
    estadisticas = obtener_estadisticas_dia()
    estadisticas['promedio_espera_formateado'] = formatear_tiempo(int(estadisticas['promedio_espera']))
    estadisticas['promedio_atencion_formateado'] = formatear_tiempo(int(estadisticas['promedio_atencion']))
    return jsonify(estadisticas)

