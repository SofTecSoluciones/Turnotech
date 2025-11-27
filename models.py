"""
Modelos de base de datos usando SQLAlchemy
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import check_password_hash

db = SQLAlchemy()

class Role(db.Model):
    """Modelo de roles de usuario"""
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    usuarios = db.relationship('User', backref='role_obj', lazy=True)
    
    def __repr__(self):
        return f'<Role {self.nombre}>'

class User(UserMixin, db.Model):
    """Modelo de usuario"""
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    usuario = db.Column(db.String(100), unique=True, nullable=False)  # Permite emails largos
    password = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False)  # admin, operario, kiosko
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    ultimo_acceso = db.Column(db.DateTime)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=True)
    
    # Relaciones
    turnos_atendidos = db.relationship('Turno', foreign_keys='Turno.asignado_a', backref='operario', lazy=True)
    logs = db.relationship('Log', backref='usuario', lazy=True)
    
    def check_password(self, password):
        """Verificar contraseña"""
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password, password)
    
    def __repr__(self):
        return f'<User {self.usuario}>'

class Motivo(db.Model):
    """Modelo de motivos de atención"""
    __tablename__ = 'motivos'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(200))
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    turnos = db.relationship('Turno', backref='motivo_obj', lazy=True)
    
    def __repr__(self):
        return f'<Motivo {self.nombre}>'

class Turno(db.Model):
    """Modelo de turno"""
    __tablename__ = 'turnos'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_turno = db.Column(db.String(20), unique=True, nullable=False)
    tipo_documento = db.Column(db.String(10), nullable=False)  # CC, TI, CE, Pasaporte
    documento = db.Column(db.String(50), nullable=False)
    motivo_id = db.Column(db.Integer, db.ForeignKey('motivos.id'), nullable=False)
    motivo = db.Column(db.String(100), nullable=False)  # Redundante para consultas rápidas
    prioridad = db.Column(db.Boolean, default=False)  # True = prioritario
    estado = db.Column(db.String(20), default='EN ESPERA')  # EN ESPERA, EN ATENCIÓN, FINALIZADO, CANCELADO
    hora_creacion = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    hora_inicio = db.Column(db.DateTime)
    hora_fin = db.Column(db.DateTime)
    asignado_a = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    tiempo_espera = db.Column(db.Integer)  # En segundos
    tiempo_atencion = db.Column(db.Integer)  # En segundos
    observaciones = db.Column(db.Text)
    
    def calcular_tiempo_espera(self):
        """Calcular tiempo de espera en segundos"""
        if self.hora_inicio:
            delta = self.hora_inicio - self.hora_creacion
            return int(delta.total_seconds())
        elif self.estado == 'EN ESPERA':
            delta = datetime.utcnow() - self.hora_creacion
            return int(delta.total_seconds())
        return 0
    
    def calcular_tiempo_atencion(self):
        """Calcular tiempo de atención en segundos"""
        if self.hora_fin and self.hora_inicio:
            delta = self.hora_fin - self.hora_inicio
            return int(delta.total_seconds())
        elif self.hora_inicio and self.estado == 'EN ATENCIÓN':
            delta = datetime.utcnow() - self.hora_inicio
            return int(delta.total_seconds())
        return 0
    
    def __repr__(self):
        return f'<Turno {self.numero_turno}>'

class Log(db.Model):
    """Modelo de logs de auditoría"""
    __tablename__ = 'logs'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    accion = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    fecha = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<Log {self.accion} - {self.fecha}>'

class Configuracion(db.Model):
    """Modelo de configuraciones del sistema"""
    __tablename__ = 'configuraciones'
    
    id = db.Column(db.Integer, primary_key=True)
    clave = db.Column(db.String(100), unique=True, nullable=False)
    valor = db.Column(db.Text)
    descripcion = db.Column(db.String(200))
    tipo = db.Column(db.String(20), default='text')  # text, number, boolean, json
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Configuracion {self.clave}>'

