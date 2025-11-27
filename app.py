"""
Aplicación principal del Sistema de Gestión de Turnos
"""
from flask import Flask
from flask_login import LoginManager
from flask_migrate import Migrate
from config import Config
from models import db, User
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.kiosk import kiosk_bp
from routes.operator import operator_bp
from routes.api import api_bp
from routes.display import display_bp

# Inicializar Flask-Migrate (se inicializa después de crear la app)
migrate = Migrate()

def create_app():
    """Factory function para crear la aplicación Flask"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Inicializar extensiones
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Configurar Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor, inicia sesión para acceder a esta página.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Registrar blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(kiosk_bp, url_prefix='/kiosk')
    app.register_blueprint(operator_bp, url_prefix='/operator')
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(display_bp)  # Sin prefijo para acceso directo
    
    # Ruta principal - redirige según rol
    @app.route('/')
    def index():
        from flask import redirect, url_for
        from flask_login import current_user
        if current_user.is_authenticated:
            if current_user.rol == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif current_user.rol == 'operario':
                return redirect(url_for('operator.dashboard'))
            elif current_user.rol == 'kiosko':
                return redirect(url_for('kiosk.index'))
        return redirect(url_for('auth.login'))
    
    # Inicializar datos por defecto (solo si las tablas existen)
    with app.app_context():
        try:
            # Verificar si las tablas existen
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tablas = inspector.get_table_names()
            tables_exist = 'usuarios' in tablas
            
            print(f"Tablas en BD: {', '.join(tablas)}")
            
            if tables_exist:
                # Crear usuario admin por defecto si no existe
                from models import Role
                admin_role = Role.query.filter_by(nombre='admin').first()
                if not admin_role:
                    admin_role = Role(nombre='admin', descripcion='Administrador del sistema')
                    db.session.add(admin_role)
                    db.session.commit()
                
                admin_user = User.query.filter_by(usuario='vargas6323@gmail.com').first()
                if not admin_user:
                    from werkzeug.security import generate_password_hash
                    admin_user = User(
                        nombre='Administrador',
                        usuario='vargas6323@gmail.com',
                        password=generate_password_hash('Vargas.2025*'),
                        rol='admin',
                        activo=True
                    )
                    db.session.add(admin_user)
                    db.session.commit()
            
            # Verificar específicamente la tabla turnos
            if 'turnos' not in tablas:
                print("⚠ ADVERTENCIA: La tabla 'turnos' no existe!")
                print("   Ejecuta: flask db upgrade")
                print("   O: python crear_tabla_turnos.py")
        except Exception as e:
            # Si hay error, probablemente las tablas no existen aún
            # Se crearán con las migraciones
            print(f"Nota: Error al verificar tablas: {e}")
            print(f"Ejecuta 'flask db upgrade' para crear las tablas.")
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)

