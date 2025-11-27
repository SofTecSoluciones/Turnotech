"""
Funciones auxiliares y helpers
"""
from datetime import datetime, timedelta
from models import Turno, db
import random
import string

def generar_numero_turno(prioridad=False):
    """Generar número de turno único y secuencial"""
    try:
        prefix = 'P' if prioridad else 'N'
        fecha = datetime.now().strftime('%Y%m%d')
        hoy_inicio = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Buscar el último turno del día con este prefijo
        try:
            ultimo_turno = Turno.query.filter(
                Turno.hora_creacion >= hoy_inicio,
                Turno.numero_turno.like(f'{prefix}-{fecha}-%')
            ).order_by(Turno.id.desc()).first()
            
            if ultimo_turno:
                # Extraer el número secuencial del último turno
                try:
                    partes = ultimo_turno.numero_turno.split('-')
                    if len(partes) >= 3:
                        numero_anterior = int(partes[-1])
                        nuevo_numero = numero_anterior + 1
                        print(f"Último turno encontrado: {ultimo_turno.numero_turno}, siguiente: {nuevo_numero}")
                    else:
                        nuevo_numero = 1
                except (ValueError, IndexError) as e:
                    print(f"Error al extraer número de {ultimo_turno.numero_turno}: {e}")
                    nuevo_numero = 1
            else:
                nuevo_numero = 1
                print(f"No hay turnos previos para {prefix}, empezando desde 1")
        except Exception as e:
            print(f"Error al buscar último turno: {e}")
            nuevo_numero = 1
        
        # Generar número de turno
        numero_turno = f'{prefix}-{fecha}-{str(nuevo_numero).zfill(4)}'
        
        # Verificar que no exista (por si hay algún problema de concurrencia)
        max_verificaciones = 50
        verificaciones = 0
        while verificaciones < max_verificaciones:
            try:
                existe = Turno.query.filter_by(numero_turno=numero_turno).first()
                if not existe:
                    break  # El número está disponible
                # Si existe, incrementar y verificar de nuevo
                nuevo_numero += 1
                numero_turno = f'{prefix}-{fecha}-{str(nuevo_numero).zfill(4)}'
                verificaciones += 1
            except Exception as e:
                print(f"Error al verificar número único: {e}")
                break
        
        print(f"Número de turno generado: {numero_turno}")
        return numero_turno
        
    except Exception as e:
        # Fallback: generar número con timestamp para garantizar unicidad
        import random
        import time
        prefix = 'P' if prioridad else 'N'
        fecha = datetime.now().strftime('%Y%m%d')
        timestamp = int(time.time() * 1000) % 10000
        numero_aleatorio = random.randint(1, 9999)
        numero_final = (timestamp + numero_aleatorio) % 10000
        numero_turno = f'{prefix}-{fecha}-{str(numero_final).zfill(4)}'
        print(f"Número de turno generado (fallback): {numero_turno}")
        return numero_turno

def obtener_siguiente_turno():
    """Obtener el siguiente turno a atender (prioritarios primero)"""
    # Primero buscar turnos prioritarios en espera
    turno_prioritario = Turno.query.filter_by(
        estado='EN ESPERA',
        prioridad=True
    ).order_by(Turno.hora_creacion.asc()).first()
    
    if turno_prioritario:
        return turno_prioritario
    
    # Si no hay prioritarios, buscar turnos normales
    turno_normal = Turno.query.filter_by(
        estado='EN ESPERA',
        prioridad=False
    ).order_by(Turno.hora_creacion.asc()).first()
    
    return turno_normal

def formatear_tiempo(segundos):
    """Formatear tiempo en segundos a formato legible"""
    if segundos < 60:
        return f"{segundos} seg"
    elif segundos < 3600:
        minutos = segundos // 60
        seg = segundos % 60
        return f"{minutos} min {seg} seg"
    else:
        horas = segundos // 3600
        minutos = (segundos % 3600) // 60
        return f"{horas} h {minutos} min"

def obtener_estadisticas_dia(fecha=None):
    """Obtener estadísticas del día"""
    if fecha is None:
        fecha = datetime.now().date()
    
    inicio_dia = datetime.combine(fecha, datetime.min.time())
    fin_dia = datetime.combine(fecha, datetime.max.time())
    
    turnos = Turno.query.filter(
        Turno.hora_creacion >= inicio_dia,
        Turno.hora_creacion <= fin_dia
    ).all()
    
    total = len(turnos)
    en_espera = len([t for t in turnos if t.estado == 'EN ESPERA'])
    en_atencion = len([t for t in turnos if t.estado == 'EN ATENCIÓN'])
    finalizados = len([t for t in turnos if t.estado == 'FINALIZADO'])
    cancelados = len([t for t in turnos if t.estado == 'CANCELADO'])
    prioritarios = len([t for t in turnos if t.prioridad])
    
    tiempos_espera = [t.calcular_tiempo_espera() for t in turnos if t.hora_inicio]
    tiempos_atencion = [t.calcular_tiempo_atencion() for t in turnos if t.hora_fin]
    
    promedio_espera = sum(tiempos_espera) / len(tiempos_espera) if tiempos_espera else 0
    promedio_atencion = sum(tiempos_atencion) / len(tiempos_atencion) if tiempos_atencion else 0
    
    return {
        'total': total,
        'en_espera': en_espera,
        'en_atencion': en_atencion,
        'finalizados': finalizados,
        'cancelados': cancelados,
        'prioritarios': prioritarios,
        'promedio_espera': promedio_espera,
        'promedio_atencion': promedio_atencion
    }

def registrar_log(usuario_id, accion, descripcion=None, ip_address=None):
    """Registrar acción en el log de auditoría"""
    try:
        from models import Log
        log = Log(
            usuario_id=usuario_id,
            accion=accion,
            descripcion=descripcion,
            ip_address=ip_address
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        # Si falla el log, no debe afectar la operación principal
        print(f"Error al registrar log (no crítico): {e}")
        db.session.rollback()

