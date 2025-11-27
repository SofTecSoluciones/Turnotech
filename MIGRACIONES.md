# 📦 Guía de Migraciones - Flask-Migrate

Este proyecto usa **Flask-Migrate** para gestionar los cambios en la base de datos de forma controlada.

## 🚀 Inicialización (Primera Vez)

### 1. Crear la base de datos en phpMyAdmin

1. Abre XAMPP y asegúrate de que MySQL esté ejecutándose
2. Accede a http://localhost/phpmyadmin
3. Crea una nueva base de datos llamada `db_turnos`
4. Selecciona collation: `utf8mb4_unicode_ci`

O ejecuta en SQL:
```sql
CREATE DATABASE db_turnos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. Configurar variables de entorno

Copia `env.example` a `.env` y configura:
```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=          # Dejar vacío si XAMPP no tiene contraseña
MYSQL_DATABASE=db_turnos
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Inicializar Flask-Migrate

**Opción A: Usar el script automático**
```bash
python migrate_init.py
```

**Opción B: Manual**
```bash
# Inicializar directorio de migraciones
flask db init

# Crear migración inicial
flask db migrate -m "Initial migration"

# Aplicar migración
flask db upgrade
```

## 📝 Comandos de Migración

### Crear una nueva migración

Cuando modifiques los modelos en `models.py`:

```bash
flask db migrate -m "Descripción del cambio"
```

Ejemplo:
```bash
flask db migrate -m "Agregar campo email a usuarios"
```

### Aplicar migraciones

Para aplicar las migraciones pendientes:

```bash
flask db upgrade
```

### Ver historial de migraciones

```bash
flask db history
```

### Revertir migración

Para deshacer la última migración:

```bash
flask db downgrade
```

Para deshacer a una versión específica:

```bash
flask db downgrade <revision_id>
```

### Ver estado actual

```bash
flask db current
```

## 🔄 Flujo de Trabajo

1. **Modificar modelos** en `models.py`
2. **Crear migración**: `flask db migrate -m "descripción"`
3. **Revisar** el archivo generado en `migrations/versions/`
4. **Aplicar migración**: `flask db upgrade`
5. **Probar** que todo funcione correctamente

## ⚠️ Importante

- **Nunca edites manualmente** los archivos de migración generados (a menos que sepas lo que haces)
- **Siempre revisa** el SQL generado antes de aplicar
- **Haz backup** de la base de datos antes de migraciones importantes
- Las migraciones se guardan en la carpeta `migrations/`

## 🐛 Solución de Problemas

### Error: "Target database is not up to date"

```bash
flask db upgrade
```

### Error: "Can't locate revision identified by"

```bash
# Ver el estado actual
flask db current

# Si hay conflicto, puedes marcar manualmente
flask db stamp head
```

### Error: "Directory migrations already exists"

El directorio ya fue inicializado. Solo necesitas crear nuevas migraciones:

```bash
flask db migrate -m "nueva migración"
flask db upgrade
```

### Reiniciar migraciones (CUIDADO - Borra todo)

```bash
# Eliminar carpeta migrations
rm -rf migrations  # Linux/Mac
rmdir /s migrations  # Windows

# Reinicializar
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

## 📋 Estructura de Migraciones

```
migrations/
├── versions/
│   ├── xxxxx_initial_migration.py
│   ├── yyyyy_add_email_field.py
│   └── ...
├── alembic.ini
└── env.py
```

## ✅ Verificación

Después de aplicar migraciones, verifica en phpMyAdmin:

1. Abre http://localhost/phpmyadmin
2. Selecciona la base de datos `db_turnos`
3. Verifica que existan las tablas:
   - `roles`
   - `usuarios`
   - `motivos`
   - `turnos`
   - `logs`
   - `configuraciones`
   - `alembic_version` (tabla de control de Flask-Migrate)

## 🎯 Comandos Rápidos

```bash
# Ver estado
flask db current

# Crear migración
flask db migrate -m "descripción"

# Aplicar
flask db upgrade

# Revertir
flask db downgrade

# Ver historial
flask db history
```

---

**Nota**: Después de la primera migración, el sistema creará automáticamente el usuario administrador por defecto (admin/admin123).

