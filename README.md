# Sistema de Gestión de Turnos

Sistema web completo para la asignación, gestión y administración de turnos desarrollado con Flask y MySQL.

## 📋 Características

- **Interfaz Kiosko**: Pantalla completa para generación de turnos con soporte para turnos prioritarios
- **Panel Operario**: Gestión de turnos en tiempo real con cola de prioridades
- **Panel Administrador**: Control total del sistema, usuarios, reportes y estadísticas
- **Sistema de Colas**: Gestión inteligente con priorización automática
- **Reportes**: Exportación a PDF y Excel
- **API REST**: Integración con sistemas externos
- **Auditoría**: Logs completos de todas las acciones

## 🚀 Requisitos Previos

- Python 3.11 o superior
- MySQL 5.7 o superior (o MariaDB 10.3+)
- pip (gestor de paquetes de Python)

## 📦 Instalación

### 1. Clonar o descargar el proyecto

```bash
cd ProyectoTurnosNicolas
```

### 2. Crear entorno virtual (recomendado)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar base de datos MySQL (XAMPP)

1. Abrir XAMPP y asegurarse de que MySQL esté ejecutándose
2. Acceder a http://localhost/phpmyadmin
3. Crear nueva base de datos llamada `db_turnos` con collation `utf8mb4_unicode_ci`

O ejecutar en SQL:
```sql
CREATE DATABASE db_turnos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Configurar variables de entorno

Copiar el archivo `env.example` a `.env` y configurar:

```bash
# Windows
copy env.example .env

# Linux/Mac
cp env.example .env
```

Editar `.env` con tus credenciales de MySQL (XAMPP normalmente no tiene contraseña):

```env
SECRET_KEY=tu-clave-secreta-muy-segura-aqui
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=              # Dejar vacío si XAMPP no tiene contraseña
MYSQL_DATABASE=db_turnos
```

### 6. Inicializar base de datos con migraciones

**Opción A: Script automático**
```bash
python migrate_init.py
```

**Opción B: Manual**
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 7. Ejecutar la aplicación

```bash
python app.py
```


La aplicación estará disponible en: `http://localhost:5000`

## 👤 Usuario Administrador Inicial

Al iniciar la aplicación por primera vez, se crea automáticamente:

- **Usuario**: `vargas6323@gmail.com`
- **Contraseña**: `Vargas.2025*`
- **Rol**: Administrador

**⚠️ IMPORTANTE**: 
- Solo el administrador puede crear nuevos usuarios
- Se recomienda cambiar la contraseña después del primer acceso
- Los usuarios se crean desde el panel de administración

## 🎯 Uso del Sistema

### Interfaz Kiosko (`/kiosk`)

1. Iniciar sesión con usuario de rol "kiosko"
2. Solicitar datos del usuario:
   - Tipo de documento (CC, TI, CE, Pasaporte, NIT)
   - Número de documento
   - Motivo de atención
   - Opción de turno prioritario
3. El sistema genera automáticamente el número de turno
4. Se muestra el turno generado con tiempo estimado

### Panel Operario (`/operator`)

1. Iniciar sesión con usuario de rol "operario"
2. Ver lista de turnos en espera (prioritarios primero)
3. Llamar siguiente turno
4. Adelantar turnos específicos si es necesario
5. Finalizar turnos en atención

### Panel Administrador (`/admin`)

1. Iniciar sesión con usuario de rol "admin"
2. **Dashboard**: Ver estadísticas y métricas en tiempo real
3. **Usuarios**: Crear, editar y gestionar usuarios del sistema
4. **Motivos**: Configurar tipos de trámites disponibles
5. **Reportes**: Generar reportes en PDF o Excel
6. **Logs**: Ver historial de acciones del sistema

## 📁 Estructura del Proyecto

```
ProyectoTurnosNicolas/
├── app.py                 # Aplicación principal Flask
├── flask_app.py           # Punto de entrada para Flask-Migrate
├── migrate_init.py        # Script de inicialización de migraciones
├── config.py              # Configuración de la aplicación
├── models.py              # Modelos de base de datos (SQLAlchemy)
├── requirements.txt        # Dependencias del proyecto
├── env.example            # Ejemplo de variables de entorno
├── .flaskenv              # Configuración Flask
├── routes/                # Módulos de rutas
│   ├── auth.py            # Autenticación
│   ├── admin.py           # Panel administrador
│   ├── kiosk.py           # Interfaz kiosko
│   ├── operator.py        # Panel operario
│   └── api.py             # API REST
├── templates/            # Plantillas HTML (Jinja2)
│   ├── base.html
│   ├── auth/
│   ├── admin/
│   ├── kiosk/
│   └── operator/
└── utils/                 # Utilidades
    ├── decorators.py      # Decoradores de permisos
    ├── helpers.py         # Funciones auxiliares
    └── reports.py         # Generación de reportes
```

## 🔒 Seguridad

- Contraseñas hasheadas con Werkzeug
- Control de acceso basado en roles
- Protección CSRF (Flask por defecto)
- Validación de entrada en backend y frontend
- Logs de auditoría de todas las acciones

## 🔌 API REST

El sistema incluye una API REST para integración externa:

- `GET /api/turnos/actual` - Obtener turno actual en atención
- `GET /api/turnos/en-espera` - Lista de turnos en espera
- `GET /api/turnos/estadisticas` - Estadísticas del día
- `GET /api/turnos` - Listar turnos con filtros

## 🐛 Solución de Problemas

### Error de conexión a MySQL

- Verificar que MySQL esté ejecutándose
- Revisar credenciales en `.env`
- Verificar que la base de datos exista

### Error al crear tablas

- Ejecutar: `python migrate_init.py`
- O manualmente: `flask db upgrade`

### Puerto 5000 en uso

- Cambiar el puerto en `app.py`: `app.run(port=5001)`

## 📝 Notas Adicionales

- Las tablas se crean con Flask-Migrate (ver `MIGRACIONES.md` para más detalles)
- Los turnos se ordenan automáticamente por prioridad
- El tiempo estimado se calcula basado en turnos en espera
- Los reportes se generan dinámicamente según filtros

## 📦 Migraciones

Para gestionar cambios en la base de datos:

```bash
# Crear nueva migración después de modificar models.py
flask db migrate -m "Descripción del cambio"

# Aplicar migraciones
flask db upgrade

# Ver estado actual
flask db current
```

Ver `MIGRACIONES.md` para documentación completa.

## 🤝 Contribuciones

Este es un proyecto de desarrollo completo. Para mejoras o correcciones, seguir las buenas prácticas de Python y Flask.

## 📄 Licencia

Este proyecto es de uso interno. Todos los derechos reservados.

---

**Desarrollado con Flask y MySQL** 🚀

