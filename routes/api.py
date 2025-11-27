"""
API REST para integración externa
"""
from flask import Blueprint, jsonify, request
from models import Turno, db
from datetime import datetime, timedelta
from utils.helpers import obtener_siguiente_turno

api_bp = Blueprint('api', __name__)

@api_bp.route('/turnos/actual', methods=['GET'])
def turno_actual():
    """Obtener el turno actual en atención (el más reciente)"""
    # Obtener el turno más reciente en atención
    turno = Turno.query.filter_by(estado='EN ATENCIÓN').order_by(Turno.hora_inicio.desc()).first()
    
    if not turno:
        return jsonify({'turno': None})
    
    # Obtener información del operador si está asignado
    operador_nombre = None
    if turno.asignado_a:
        from models import User
        operador = User.query.get(turno.asignado_a)
        if operador:
            operador_nombre = operador.nombre
    
    return jsonify({
        'turno': {
            'numero': turno.numero_turno,
            'tipo_documento': turno.tipo_documento,
            'documento': turno.documento,
            'motivo': turno.motivo,
            'prioridad': turno.prioridad,
            'hora_inicio': turno.hora_inicio.isoformat() if turno.hora_inicio else None,
            'operador': operador_nombre
        }
    })

@api_bp.route('/turnos/en-espera', methods=['GET'])
def turnos_en_espera():
    """Obtener lista de turnos en espera"""
    turnos_prioritarios = Turno.query.filter_by(
        estado='EN ESPERA',
        prioridad=True
    ).order_by(Turno.hora_creacion.asc()).all()
    
    turnos_normales = Turno.query.filter_by(
        estado='EN ESPERA',
        prioridad=False
    ).order_by(Turno.hora_creacion.asc()).all()
    
    def turno_to_dict(turno):
        return {
            'id': turno.id,
            'numero': turno.numero_turno,
            'prioridad': turno.prioridad,
            'hora_creacion': turno.hora_creacion.isoformat(),
            'tiempo_espera': turno.calcular_tiempo_espera()
        }
    
    return jsonify({
        'prioritarios': [turno_to_dict(t) for t in turnos_prioritarios],
        'normales': [turno_to_dict(t) for t in turnos_normales]
    })

@api_bp.route('/turnos/estadisticas', methods=['GET'])
def estadisticas():
    """Obtener estadísticas del día"""
    from utils.helpers import obtener_estadisticas_dia
    
    fecha = request.args.get('fecha')
    if fecha:
        fecha_obj = datetime.strptime(fecha, '%Y-%m-%d').date()
    else:
        fecha_obj = None
    
    stats = obtener_estadisticas_dia(fecha_obj)
    return jsonify(stats)

@api_bp.route('/turnos', methods=['GET'])
def listar_turnos():
    """Listar turnos con filtros"""
    estado = request.args.get('estado')
    fecha = request.args.get('fecha')
    limit = request.args.get('limit', 100, type=int)
    
    query = Turno.query
    
    if estado:
        query = query.filter_by(estado=estado)
    
    if fecha:
        fecha_obj = datetime.strptime(fecha, '%Y-%m-%d')
        fecha_fin = fecha_obj + timedelta(days=1)
        query = query.filter(
            Turno.hora_creacion >= fecha_obj,
            Turno.hora_creacion < fecha_fin
        )
    
    turnos = query.order_by(Turno.hora_creacion.desc()).limit(limit).all()
    
    return jsonify({
        'turnos': [{
            'id': t.id,
            'numero': t.numero_turno,
            'tipo_documento': t.tipo_documento,
            'documento': t.documento,
            'motivo': t.motivo,
            'prioridad': t.prioridad,
            'estado': t.estado,
            'hora_creacion': t.hora_creacion.isoformat(),
            'hora_inicio': t.hora_inicio.isoformat() if t.hora_inicio else None,
            'hora_fin': t.hora_fin.isoformat() if t.hora_fin else None
        } for t in turnos]
    })

