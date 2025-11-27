"""
Script para inicializar Flask-Migrate y crear la primera migración
Ejecutar: python migrate_init.py
"""
from app import create_app
from flask_migrate import init, migrate, upgrade
from models import db

app = create_app()

with app.app_context():
    try:
        # Inicializar el directorio de migraciones (solo la primera vez)
        print("Inicializando Flask-Migrate...")
        init(directory='migrations')
        print("✓ Directorio de migraciones creado")
        
        # Crear migración inicial
        print("\nCreando migración inicial...")
        migrate(message='Initial migration')
        print("✓ Migración inicial creada")
        
        # Aplicar migración
        print("\nAplicando migración a la base de datos...")
        upgrade()
        print("✓ Migración aplicada correctamente")
        
        print("\n✅ ¡Base de datos inicializada correctamente!")
        print("\nPróximos pasos:")
        print("1. Ejecuta 'flask db migrate -m \"descripción\"' para crear nuevas migraciones")
        print("2. Ejecuta 'flask db upgrade' para aplicar migraciones")
        
    except Exception as e:
        if "already exists" in str(e) or "ya existe" in str(e).lower():
            print("⚠ El directorio de migraciones ya existe.")
            print("Para crear una nueva migración, ejecuta:")
            print("  flask db migrate -m \"descripción del cambio\"")
            print("\nPara aplicar migraciones pendientes:")
            print("  flask db upgrade")
        else:
            print(f"❌ Error: {e}")
            raise

