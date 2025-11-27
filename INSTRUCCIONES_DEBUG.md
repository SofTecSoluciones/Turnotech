# 🔍 Instrucciones para Debuggear la Creación de Turnos

## Pasos para identificar el problema:

### 1. Inicia el servidor
```bash
python app.py
```

### 2. Abre el navegador
- Ve a: `http://localhost:5000`
- Inicia sesión como admin: `vargas6323@gmail.com` / `Vargas.2025*`
- Ve a: `http://localhost:5000/kiosk`

### 3. Abre la consola del navegador (F12)
- Ve a la pestaña "Console"
- Deberías ver: `✓ jQuery cargado, inicializando formulario...`
- Deberías ver: `✓ Formulario configurado correctamente`

### 4. Intenta crear un turno
- Completa el formulario
- Haz clic en "Generar Turno"
- **Observa la consola del navegador:**
  - ¿Ves "Formulario enviado"?
  - ¿Ves "Datos: {...}"?
  - ¿Ves "Enviando petición AJAX a /kiosk/generar-turno"?
  - ¿Ves algún error en rojo?

### 5. Observa la terminal del servidor
- ¿Ves "CREAR TURNO - INICIO"?
- ¿Ves "Form data: {...}"?
- ¿Ves "✓✓✓ COMMIT EXITOSO"?
- ¿Ves algún error?

### 6. Verifica en la base de datos
- Abre phpMyAdmin: `http://localhost/phpmyadmin`
- Selecciona la base de datos `db_turnos`
- Ve a la tabla `turnos`
- ¿Hay turnos creados?

## Posibles problemas y soluciones:

### Problema 1: No ves logs en la consola del navegador
**Causa:** jQuery no está cargado o hay un error de JavaScript
**Solución:** Verifica que jQuery esté cargado (deberías ver el mensaje en consola)

### Problema 2: No ves logs en la terminal del servidor
**Causa:** La petición no está llegando al servidor
**Solución:** 
- Verifica que estés logueado
- Verifica que tengas rol "kiosko" o "admin"
- Revisa la consola del navegador para ver el error AJAX

### Problema 3: Ves "COMMIT EXITOSO" pero no hay turnos en BD
**Causa:** El commit no está persistiendo los datos
**Solución:** 
- Verifica que XAMPP esté corriendo
- Verifica la conexión a la BD en `config.py`
- Revisa los logs de MySQL

### Problema 4: Error de autenticación (401 o 403)
**Causa:** No estás logueado o no tienes permisos
**Solución:**
- Asegúrate de estar logueado
- Verifica que tu usuario tenga rol "kiosko" o "admin"

## Información que necesito:

Por favor, comparte:
1. **Logs de la consola del navegador** (F12 → Console)
2. **Logs de la terminal del servidor** (cuando intentas crear un turno)
3. **Cantidad de turnos en la BD** (desde phpMyAdmin)
4. **Mensaje de error exacto** (si aparece alguno)

