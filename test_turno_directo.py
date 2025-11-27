"""
Script para probar la creación de turnos directamente
"""
import sys
import os

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from models import Turno, Motivo, User
from datetime import datetime
from utils.helpers import generar_numero_turno

app = create_app()

with app.app_context():
    print("=" * 70)
    print("PRUEBA DIRECTA DE CREACIÓN DE TURNOS")
    print("=" * 70)
    
    # 1. Verificar conexión
    try:
        db.engine.connect()
        print("✓ Conexión a BD exitosa")
    except Exception as e:
        print(f"✗ Error de conexión: {e}")
        sys.exit(1)
    
    # 2. Verificar tabla turnos
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tablas = inspector.get_table_names()
    print(f"\nTablas en BD: {', '.join(tablas)}")
    
    if 'turnos' not in tablas:
        print("✗ ERROR: La tabla 'turnos' NO existe!")
        print("Ejecuta: flask db upgrade")
        sys.exit(1)
    else:
        print("✓ Tabla 'turnos' existe")
    
    # 3. Verificar motivos
    motivos = Motivo.query.filter_by(activo=True).all()
    if not motivos:
        print("\n✗ ERROR: No hay motivos activos!")
        print("Crea al menos un motivo desde /admin/motivos")
        sys.exit(1)
    
    motivo = motivos[0]
    print(f"\n✓ Motivo encontrado: {motivo.nombre} (ID: {motivo.id})")
    
    # 4. Intentar crear turno
    print("\n" + "=" * 70)
    print("INTENTANDO CREAR TURNO...")
    print("=" * 70)
    
    try:
        # Generar número
        numero_turno = generar_numero_turno(False)
        print(f"1. Número generado: {numero_turno}")
        
        # Verificar que no exista
        existe = Turno.query.filter_by(numero_turno=numero_turno).first()
        if existe:
            print(f"⚠ El número {numero_turno} ya existe, generando otro...")
            numero_turno = generar_numero_turno(False)
            print(f"   Nuevo número: {numero_turno}")
        
        # Crear turno
        print("2. Creando objeto Turno...")
        turno = Turno(
            numero_turno=numero_turno,
            tipo_documento='CC',
            documento='1234567890',
            motivo_id=motivo.id,
            motivo=motivo.nombre,
            prioridad=False,
            estado='EN ESPERA',
            hora_creacion=datetime.utcnow()
        )
        print(f"   Turno creado: {turno}")
        print(f"   ID antes de add: {turno.id}")
        
        # Agregar a sesión
        print("3. Agregando a sesión...")
        db.session.add(turno)
        print("   ✓ Agregado")
        
        # Flush
        print("4. Haciendo flush...")
        db.session.flush()
        print(f"   ✓ Flush exitoso - ID: {turno.id}")
        
        # Commit
        print("5. Haciendo commit...")
        db.session.commit()
        print(f"   ✓✓✓ COMMIT EXITOSO - ID: {turno.id}, Numero: {turno.numero_turno}")
        
        # Verificar
        print("6. Verificando en BD...")
        db.session.expire_all()
        turno_verificado = Turno.query.filter_by(numero_turno=numero_turno).first()
        
        if turno_verificado:
            print(f"   ✓✓✓ TURNO VERIFICADO EN BD!")
            print(f"      ID: {turno_verificado.id}")
            print(f"      Numero: {turno_verificado.numero_turno}")
            print(f"      Documento: {turno_verificado.documento}")
            print(f"      Estado: {turno_verificado.estado}")
            
            # Contar turnos
            total = Turno.query.count()
            print(f"\n   Total de turnos en BD: {total}")
            
            print("\n" + "=" * 70)
            print("✓✓✓ PRUEBA EXITOSA - Los turnos SÍ se pueden crear")
            print("=" * 70)
        else:
            print("   ✗✗✗ ERROR: Turno NO encontrado después del commit!")
            print("\n" + "=" * 70)
            print("✗ PROBLEMA: El commit no está guardando los datos")
            print("=" * 70)
            sys.exit(1)
            
    except Exception as e:
        db.session.rollback()
        import traceback
        print("\n" + "=" * 70)
        print("✗ ERROR AL CREAR TURNO")
        print("=" * 70)
        print(f"Error: {str(e)}")
        print(f"Tipo: {type(e).__name__}")
        print("\nTraceback completo:")
        print(traceback.format_exc())
        print("=" * 70)
        sys.exit(1)

