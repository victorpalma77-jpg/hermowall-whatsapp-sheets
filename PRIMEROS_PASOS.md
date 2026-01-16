# 🚀 Primeros Pasos: Implementación Práctica

## ⏱️ Tiempo Total Estimado: 4-6 horas

Este documento te guía paso a paso desde cero hasta tener la aplicación funcionando en producción.

---

## 📋 Fase 1: Preparación (30 minutos)

### Paso 1.1: Crear Cuenta de Meta (si no la tienes)

1. Ir a [Meta Developers](https://developers.facebook.com)
2. Click en **My Apps** → **Create App**
3. Seleccionar tipo: **Business**
4. Llenar formulario:
   - App Name: `Thermowall Materials`
   - App Contact Email: tu@email.com
   - App Purpose: Seleccionar **Business**
5. Click **Create App**

**Resultado esperado:** Tienes un App ID

---

### Paso 1.2: Crear Cuenta de Google Cloud (si no la tienes)

1. Ir a [Google Cloud Console](https://console.cloud.google.com)
2. Click en **Select a Project** → **New Project**
3. Nombre: `Thermowall`
4. Click **Create**
5. Esperar a que se cree (2-3 minutos)

**Resultado esperado:** Proyecto creado y seleccionado

---

### Paso 1.3: Clonar el Repositorio

```bash
# En tu computadora
git clone <url_del_repositorio>
cd thermowall-whatsapp-sheets

# O descargar los archivos que te entregué
# y colocarlos en una carpeta
```

**Verificar:**
```bash
ls -la
# Deberías ver: src/, *.md, requirements.txt, .env.example
```

---

## 🔑 Fase 2: Configurar WhatsApp (1 hora)

### Paso 2.1: Agregar Producto WhatsApp

1. En Meta Developers, ir a tu app
2. En **Products**, buscar **WhatsApp**
3. Click **Set Up**
4. Seleccionar **WhatsApp Business Platform**
5. Click **Continue**

**Resultado esperado:** WhatsApp agregado a tu app

---

### Paso 2.2: Obtener Credenciales de WhatsApp

1. En **WhatsApp > Getting Started**, seguir los pasos
2. Seleccionar o crear número de teléfono
3. En **API Setup**, copiar y guardar en un archivo de texto:

```
WHATSAPP_PHONE_NUMBER_ID = 1234567890123456
WHATSAPP_BUSINESS_ACCOUNT_ID = 1234567890123456
```

**Verificar:** Los IDs tienen 16 dígitos

---

### Paso 2.3: Generar Token de Acceso

1. En **Settings > User Roles**, crear usuario de sistema
2. Nombre: `thermowall_bot`
3. Role: **Admin**
4. Click **Create User**
5. Generar token:
   - Click en el usuario creado
   - **Generate Token**
   - Permisos: Seleccionar todos los relacionados a WhatsApp
   - Expiración: **No expira** (o máximo)
6. Copiar token (es muy largo):

```
WHATSAPP_ACCESS_TOKEN = EAABsbCS1iHgBAxxxxxxxxxxxxxx...
```

⚠️ **IMPORTANTE:** Guarda este token en un lugar seguro. No lo compartas.

**Verificar:** El token comienza con `EAAB` y tiene más de 100 caracteres

---

### Paso 2.4: Generar Verify Token

Este es un token secreto que solo tú conoces:

```bash
# En terminal
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Copiar el resultado:
```
WHATSAPP_VERIFY_TOKEN = abc123def456ghi789jkl012mno345pqr678stu
```

**Verificar:** Es una cadena aleatoria de 64 caracteres

---

## 📊 Fase 3: Configurar Google Sheets (45 minutos)

### Paso 3.1: Habilitar APIs en Google Cloud

1. En Google Cloud Console
2. Ir a **APIs & Services > Library**
3. Buscar: `Google Sheets API`
4. Click en resultado
5. Click **Enable**
6. Esperar 30 segundos
7. Repetir para: `Google Drive API`

**Verificar:** Ambas APIs muestran "API enabled"

---

### Paso 3.2: Crear Service Account

1. En **APIs & Services > Credentials**
2. Click **Create Credentials > Service Account**
3. Llenar:
   - Service account name: `thermowall-bot`
   - Description: `Bot para solicitudes de materiales`
4. Click **Create and Continue**
5. En "Grant this service account access to project":
   - Role: **Editor**
6. Click **Continue**
7. Click **Create Key**
8. Tipo: **JSON**
9. Click **Create**

**Resultado:** Se descarga un archivo JSON

---

### Paso 3.3: Guardar Credenciales de Google

1. Renombrar el archivo descargado a: `google-service-account.json`
2. Mover a: `credentials/google-service-account.json`

```bash
# En terminal
mv ~/Downloads/google-service-account.json ./credentials/
```

3. Abrir el archivo y copiar el email:

```json
{
  "type": "service_account",
  "project_id": "thermowall-xxx",
  "private_key_id": "...",
  "private_key": "-----BEGIN PRIVATE KEY-----\n...",
  "client_email": "thermowall-bot@thermowall-xxx.iam.gserviceaccount.com",
  ...
}
```

Copiar: `GOOGLE_SERVICE_ACCOUNT_EMAIL = thermowall-bot@thermowall-xxx.iam.gserviceaccount.com`

**Verificar:** El archivo JSON está en `credentials/` y tiene la estructura correcta

---

### Paso 3.4: Crear Google Sheet

1. Ir a [Google Sheets](https://sheets.google.com)
2. Click **+ Crear nueva hoja de cálculo**
3. Nombre: `Thermowall - Solicitudes`
4. En la primera pestaña, renombrar a: `Solicitudes`
5. En fila 1, agregar encabezados (copiar exactamente):

| A | B | C | D | E | F | G | H | I | J |
|---|---|---|---|---|---|---|---|---|---|
| ID Solicitud | Fecha | Hora | Teléfono | Nombre | Para cuándo | Obra | Materiales | Estado | Timestamp |

6. Guardar (Ctrl+S)
7. De la URL, copiar el ID:

```
https://docs.google.com/spreadsheets/d/1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t/edit
                                        ↑ ESTE ES EL ID
```

```
GOOGLE_SHEET_ID = 1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t
```

**Verificar:** El ID tiene más de 30 caracteres

---

### Paso 3.5: Compartir Google Sheet

1. En la hoja, click **Share** (arriba a la derecha)
2. Pegar el email de Service Account: `thermowall-bot@thermowall-xxx.iam.gserviceaccount.com`
3. Dar acceso: **Editor**
4. Click **Share**

**Verificar:** El email aparece en la lista de compartidos

---

## 💻 Fase 4: Configurar Aplicación Localmente (1 hora)

### Paso 4.1: Instalar Python y Dependencias

```bash
# Verificar Python (debe ser 3.9+)
python3 --version

# Crear entorno virtual
python3 -m venv venv

# Activar entorno
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

**Verificar:**
```bash
pip list | grep fastapi
# Debe mostrar: fastapi 0.104.1
```

---

### Paso 4.2: Instalar Redis

**En macOS:**
```bash
brew install redis
redis-server  # Ejecutar en terminal separada
```

**En Ubuntu/Linux:**
```bash
sudo apt-get install redis-server
redis-server  # Ejecutar en terminal separada
```

**En Windows:**
- Descargar desde: https://github.com/microsoftarchive/redis/releases
- O usar WSL2

**Verificar:**
```bash
redis-cli ping
# Debe responder: PONG
```

---

### Paso 4.3: Completar Archivo .env

1. Copiar el archivo de ejemplo:
```bash
cp .env.example .env
```

2. Abrir `.env` en editor de texto
3. Reemplazar los valores (usa los que copiaste antes):

```env
# ========== ENVIRONMENT ==========
ENVIRONMENT=development
LOG_LEVEL=INFO

# ========== WHATSAPP ==========
WHATSAPP_VERIFY_TOKEN=abc123def456ghi789jkl012mno345pqr678stu
WHATSAPP_ACCESS_TOKEN=EAABsbCS1iHgBAxxxxxxxxxxxxxx...
WHATSAPP_PHONE_NUMBER_ID=1234567890123456
WHATSAPP_BUSINESS_ACCOUNT_ID=1234567890123456

# ========== GOOGLE ==========
GOOGLE_SHEET_ID=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t
GOOGLE_CREDENTIALS_PATH=./credentials/google-service-account.json
GOOGLE_SERVICE_ACCOUNT_EMAIL=thermowall-bot@thermowall-xxx.iam.gserviceaccount.com

# ========== REDIS ==========
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# ========== APLICACIÓN ==========
HOST=0.0.0.0
PORT=8000
TICKET_TTL=600
```

**Verificar:**
```bash
cat .env | grep WHATSAPP_PHONE_NUMBER_ID
# Debe mostrar tu ID
```

---

### Paso 4.4: Ejecutar Aplicación Localmente

```bash
# Terminal 1: Asegurar que Redis está corriendo
redis-server

# Terminal 2: Ejecutar aplicación
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**Resultado esperado:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

---

### Paso 4.5: Verificar que Funciona

En navegador o terminal:

```bash
curl http://localhost:8000/health
```

**Resultado esperado:**
```json
{
  "status": "ok",
  "environment": "development",
  "redis": true,
  "whatsapp": true,
  "sheets": true
}
```

✅ **¡La aplicación está corriendo!**

---

## 🌐 Fase 5: Exponer con ngrok (30 minutos)

### Paso 5.1: Instalar ngrok

```bash
# Descargar desde https://ngrok.com/download
# O en macOS:
brew install ngrok

# Verificar
ngrok --version
```

---

### Paso 5.2: Exponer Aplicación

```bash
# Terminal 3: Ejecutar ngrok
ngrok http 8000
```

**Resultado esperado:**
```
ngrok                                       (Ctrl+C to quit)

Session Status                online
Account                       your-email@example.com
Version                        3.x.x
Region                         us (United States)
Latency                        45ms
Web Interface                  http://127.0.0.1:4040

Forwarding                     https://abc123.ngrok.io -> http://localhost:8000
```

**Copiar la URL:** `https://abc123.ngrok.io`

---

### Paso 5.3: Configurar Webhook en Meta

1. En Meta Developers, ir a tu app
2. **WhatsApp > Configuration**
3. En **Webhook URL**, pegar:
```
https://abc123.ngrok.io/webhook/whatsapp
```

4. En **Verify Token**, pegar:
```
abc123def456ghi789jkl012mno345pqr678stu
```

5. En **Subscribe to this field**, seleccionar:
   - ✅ messages
   - ✅ message_status

6. Click **Verify and Save**

**Resultado esperado:** Webhook verificado y guardado

---

## 📱 Fase 6: Prueba Inicial (15 minutos)

### Paso 6.1: Enviar Mensaje de Prueba

1. Desde WhatsApp (tu número personal), enviar un mensaje al número de Thermowall
2. Mensaje: `Hola`

**Resultado esperado:**
- Recibes respuesta automática
- En terminal, ves logs del evento

---

### Paso 6.2: Completar Flujo de Prueba

Enviar estos mensajes en orden:

```
1. Hola
   → Respuesta: Bienvenida + pregunta por nombre

2. Juan Pérez
   → Respuesta: Confirmación + pregunta por fecha

3. 15/01/2026 14:00
   → Respuesta: Confirmación + pregunta por ubicación

4. Obra Centro, Providencia
   → Respuesta: Confirmación + pedir materiales

5. 20 - sacos - cemento
   → Respuesta: Material anotado

6. 15 - metros - tubo PVC
   → Respuesta: Material anotado

7. LISTO
   → Respuesta: Resumen + ID de solicitud
```

**Verificar en Google Sheets:**
- Nueva fila agregada
- Todos los datos correctos
- Estado: COMPLETADO

✅ **¡El flujo completo funciona!**

---

## 🚀 Fase 7: Despliegue en Producción (2-3 horas)

### Opción A: Heroku (Recomendado para comenzar)

#### Paso 7A.1: Crear Cuenta en Heroku

1. Ir a [Heroku](https://www.heroku.com)
2. Sign up
3. Verificar email

#### Paso 7A.2: Instalar Heroku CLI

```bash
# macOS
brew tap heroku/brew && brew install heroku

# Ubuntu/Linux
curl https://cli-assets.heroku.com/install-ubuntu.sh | sh

# Windows
# Descargar desde https://devcenter.heroku.com/articles/heroku-cli
```

#### Paso 7A.3: Crear Aplicación en Heroku

```bash
# Login
heroku login

# Crear app
heroku create thermowall-materials

# Agregar Redis
heroku addons:create heroku-redis:premium-0

# Configurar variables de entorno
heroku config:set ENVIRONMENT=production
heroku config:set WHATSAPP_VERIFY_TOKEN=abc123...
heroku config:set WHATSAPP_ACCESS_TOKEN=EAAB...
heroku config:set WHATSAPP_PHONE_NUMBER_ID=1234...
heroku config:set WHATSAPP_BUSINESS_ACCOUNT_ID=1234...
heroku config:set GOOGLE_SHEET_ID=1a2b3c...
heroku config:set GOOGLE_SERVICE_ACCOUNT_EMAIL=thermowall-bot@...
```

#### Paso 7A.4: Crear Archivo Procfile

```bash
# En raíz del proyecto
echo "web: python -m uvicorn src.main:app --host 0.0.0.0 --port \$PORT" > Procfile
```

#### Paso 7A.5: Crear Archivo runtime.txt

```bash
echo "python-3.11.7" > runtime.txt
```

#### Paso 7A.6: Subir Credenciales de Google

```bash
# Convertir archivo JSON a base64
base64 -i credentials/google-service-account.json

# Copiar el resultado y ejecutar:
heroku config:set GOOGLE_CREDENTIALS_BASE64=<resultado_base64>
```

#### Paso 7A.7: Desplegar

```bash
# Agregar archivos
git add Procfile runtime.txt

# Commit
git commit -m "Add Heroku configuration"

# Desplegar
git push heroku main

# Ver logs
heroku logs --tail
```

#### Paso 7A.8: Actualizar Webhook en Meta

1. En Meta Developers
2. **WhatsApp > Configuration**
3. Webhook URL: `https://thermowall-materials.herokuapp.com/webhook/whatsapp`
4. Verify Token: tu token
5. Click **Verify and Save**

**Resultado esperado:** Webhook verificado en producción

---

### Opción B: AWS EC2 (Para mayor control)

Ver sección completa en `DEPLOYMENT.md`

---

## ✅ Checklist de Verificación Final

Antes de considerar listo el proyecto:

- [ ] Aplicación corriendo localmente
- [ ] Redis conectado
- [ ] Google Sheets recibiendo datos
- [ ] Webhook verificado en Meta
- [ ] Flujo completo funcionando
- [ ] Mensajes de prueba guardados en Sheets
- [ ] Aplicación desplegada en producción
- [ ] Webhook actualizado a URL de producción
- [ ] Prueba en producción exitosa
- [ ] Logs monitoreados
- [ ] Backups de Google Sheets configurados

---

## 🐛 Troubleshooting Rápido

### Error: "Redis connection refused"
```bash
# Verificar que Redis está corriendo
redis-cli ping
# Debe responder: PONG

# Si no está corriendo:
redis-server
```

### Error: "Invalid signature"
- Verificar que `WHATSAPP_VERIFY_TOKEN` en `.env` coincide con Meta
- Verificar que el webhook recibe el header `X-Hub-Signature`

### Error: "Google Sheets permission denied"
- Verificar que el archivo JSON está en `credentials/google-service-account.json`
- Verificar que la hoja fue compartida con el email de Service Account
- Verificar que el email está correcto en `.env`

### Error: "WhatsApp API error 400"
- Verificar que el número de teléfono está en formato E.164 (ej: +56912345678)
- Verificar que el número está verificado en Meta

---

## 📞 Soporte

Si tienes problemas:

1. Revisar los logs:
```bash
# Local
tail -f logs/app.log

# Heroku
heroku logs --tail
```

2. Verificar health check:
```bash
curl https://thermowall-materials.herokuapp.com/health
```

3. Revisar documentación:
   - `DEPLOYMENT.md` - Guía completa
   - `STATE_MACHINE.md` - Lógica de conversación
   - `TEST_CASES.md` - Casos de prueba

---

## 🎉 ¡Listo!

Una vez completados todos los pasos, tendrás:

✅ Aplicación corriendo en producción
✅ Webhook de WhatsApp funcionando
✅ Google Sheets recibiendo solicitudes
✅ Flujo conversacional automático
✅ Registro permanente de solicitudes

**Tiempo total: 4-6 horas desde cero a producción**

¡Ahora los trabajadores de Thermowall pueden solicitar materiales por WhatsApp! 🚀
