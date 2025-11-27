"""
Rutas para pantalla pública de turnos llamados
"""
from flask import Blueprint, render_template
from models import Turno, db

display_bp = Blueprint('display', __name__)

@display_bp.route('/display')
@display_bp.route('/pantalla')
def mostrar_turnos():
    """Pantalla pública para mostrar turnos llamados"""
    # Obtener el turno actual en atención
    turno_actual = Turno.query.filter_by(estado='EN ATENCIÓN').order_by(Turno.hora_inicio.desc()).first()
    
    # Obtener últimos turnos llamados (historial reciente)
    turnos_recientes = Turno.query.filter(
        Turno.estado.in_(['EN ATENCIÓN', 'FINALIZADO'])
    ).order_by(Turno.hora_inicio.desc()).limit(5).all()
    
    return render_template('display/turnos.html', 
                         turno_actual=turno_actual,
                         turnos_recientes=turnos_recientes)

