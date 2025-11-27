"""
Rutas del módulo Kiosko
"""
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import Turno, Motivo, db
from datetime import datetime
from utils.decorators import kiosko_required
from utils.helpers import generar_numero_turno, registrar_log

kiosk_bp = Blueprint('kiosk', __name__)

@kiosk_bp.route('/')
@login_required
@kiosko_required
def index():
    """Pantalla principal del kiosko"""
    motivos = Motivo.query.filter_by(activo=True).all()
    tipos_documento = ['CC', 'TI', 'CE', 'Pasaporte', 'NIT']
    return render_template('kiosk/index.html', motivos=motivos, tipos_documento=tipos_documento)

@kiosk_bp.route('/generar-turno', methods=['POST'])
@login_required
@kiosko_required
def generar_turno():
    """Generar un nuevo turno"""
    print("\n" + "="*60)
    print("CREAR TURNO - INICIO")
    print("="*60)
    print(f"Usuario: {current_user.usuario}")
    print(f"Form data: {dict(request.form)}")
    
    try:
        # Obtener datos
        tipo_documento = request.form.get('tipo_documento')
        documento = request.form.get('documento')
        motivo_id = request.form.get('motivo_id')
        prioridad_str = request.form.get('prioridad', 'false')
        
        print(f"Datos recibidos: tipo={tipo_documento}, doc={documento}, motivo={motivo_id}, prioridad={prioridad_str}")
        
        # Validar
        if not all([tipo_documento, documento, motivo_id]):
            print("ERROR: Campos faltantes")
            return jsonify({'success': False, 'message': 'Todos los campos son obligatorios'}), 400
        
        # Procesar prioridad
        prioridad = prioridad_str.lower() in ('true', '1', 'on') if isinstance(prioridad_str, str) else bool(prioridad_str)
        print(f"Prioridad procesada: {prioridad}")
        
        # Verificar motivo
        motivo = Motivo.query.get(int(motivo_id))
        if not motivo or not motivo.activo:
            print(f"ERROR: Motivo inválido - motivo_id={motivo_id}")
            return jsonify({'success': False, 'message': 'Motivo inválido'}), 400
        
        print(f"Motivo encontrado: {motivo.nombre}")
        
        # Generar número de turno
        numero_turno = generar_numero_turno(prioridad)
        print(f"Número generado: {numero_turno}")
        
        # Verificar que no exista
        if Turno.query.filter_by(numero_turno=numero_turno).first():
            print(f"⚠ Número {numero_turno} ya existe, generando otro...")
            numero_turno = generar_numero_turno(prioridad)
            print(f"Nuevo número: {numero_turno}")
        
        # Crear turno
        turno = Turno(
            numero_turno=numero_turno,
            tipo_documento=tipo_documento,
            documento=documento,
            motivo_id=int(motivo_id),
            motivo=motivo.nombre,
            prioridad=prioridad,
            estado='EN ESPERA',
            hora_creacion=datetime.utcnow()
        )
        
        print(f"Turno creado: {turno}")
        
        # Guardar
        db.session.add(turno)
        print("Turno agregado a sesión")
        
        # Flush para obtener ID
        db.session.flush()
        print(f"Flush exitoso - ID: {turno.id}")
        
        # Commit
        db.session.commit()
        print(f"✓✓✓ COMMIT EXITOSO - Turno ID: {turno.id}, Numero: {turno.numero_turno}")
        
        # Verificar que se guardó
        turno_verificado = Turno.query.filter_by(numero_turno=numero_turno).first()
        if turno_verificado:
            print(f"✓ Turno verificado en BD: ID={turno_verificado.id}")
        else:
            print("✗ ERROR: Turno no encontrado después del commit!")
        
        # Registrar log
        try:
            registrar_log(current_user.id, 'GENERAR_TURNO', f'Turno {numero_turno} generado', request.remote_addr)
        except Exception as log_err:
            print(f"Advertencia: Error al registrar log: {log_err}")
        
        # Calcular tiempo estimado
        turnos_en_espera = Turno.query.filter_by(estado='EN ESPERA').count()
        tiempo_estimado = turnos_en_espera * 5
        
        print("="*60)
        print("CREAR TURNO - EXITOSO")
        print("="*60)
        
        return jsonify({
            'success': True,
            'turno': {
                'numero': turno.numero_turno,
                'tipo': 'Prioritario' if prioridad else 'Normal',
                'hora_llegada': turno.hora_creacion.strftime('%H:%M:%S'),
                'tiempo_estimado': tiempo_estimado,
                'motivo': motivo.nombre
            },
            'turno_id': turno.id
        })
        
    except Exception as e:
        db.session.rollback()
        import traceback
        print("="*60)
        print("ERROR AL CREAR TURNO")
        print("="*60)
        print(f"Error: {str(e)}")
        print(f"Tipo: {type(e).__name__}")
        print("Traceback:")
        print(traceback.format_exc())
        print("="*60)
        return jsonify({
            'success': False, 
            'message': f'Error al generar turno: {str(e)}'
        }), 500

@kiosk_bp.route('/turno/<numero_turno>')
@login_required
@kiosko_required
def ver_turno(numero_turno):
    """Ver detalles de un turno generado"""
    turno = Turno.query.filter_by(numero_turno=numero_turno).first_or_404()
    return render_template('kiosk/turno.html', turno=turno)
