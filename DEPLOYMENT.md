# Guía de Despliegue: WhatsApp + Google Sheets

## 1. Requisitos Previos

### Software Requerido
- Python 3.9+
- Redis 6.0+
- Git
- ngrok (para testing local)

### Cuentas y Credenciales
- Cuenta de Meta (Facebook Business)
- Cuenta de Google Cloud
- Número de teléfono para WhatsApp Business

---

## 2. Configuración de WhatsApp Cloud API

### Paso 1: Crear Aplicación en Meta

1. Ir a [Meta Developers](https://developers.facebook.com)
2. Crear nueva aplicación (tipo: Business)
3. Agregar producto: WhatsApp
4. En **Settings > Basic**, copiar:
   - App ID
   - App Secret

### Paso 2: Obtener Credenciales de WhatsApp

1. En **WhatsApp > Getting Started**, seguir los pasos
2. Crear o usar número de teléfono existente
3. En **API Setup**, copiar:
   - **Phone Number ID**: `WHATSAPP_PHONE_NUMBER_ID`
   - **Business Account ID**: `WHATSAPP_BUSINESS_ACCOUNT_ID`

### Paso 3: Generar Token de Acceso

1. En **Settings > User Roles**, crear usuario de sistema
2. Generar token con permisos:
   - `whatsapp_business_messaging`
   - `whatsapp_business_management`
3. Copiar token: `WHATSAPP_ACCESS_TOKEN`

### Paso 4: Configurar Webhook

1. En **WhatsApp > Configuration**, configurar webhook:
   - **Callback URL**: `https://tu-dominio.com/webhook/whatsapp`
   - **Verify Token**: Generar cadena aleatoria (ej: `abc123def456`)
   - Copiar: `WHATSAPP_VERIFY_TOKEN`

2. Suscribirse a eventos:
   - `messages`
   - `message_status`

---

## 3. Configuración de Google Sheets API

### Paso 1: Crear Proyecto en Google Cloud

1. Ir a [Google Cloud Console](https://console.cloud.google.com)
2. Crear nuevo proyecto: "Thermowall"
3. Habilitar APIs:
   - Google Sheets API
   - Google Drive API

### Paso 2: Crear Service Account

1. En **IAM & Admin > Service Accounts**, crear nueva cuenta
2. Nombre: `thermowall-bot`
3. Otorgar rol: `Editor`
4. Crear clave JSON:
   - Click en cuenta creada
   - **Keys > Add Key > Create new key**
   - Tipo: JSON
   - Descargar archivo

### Paso 3: Crear Google Sheet

1. Crear nueva hoja en [Google Sheets](https://sheets.google.com)
2. Nombre: "Thermowall - Solicitudes"
3. Crear pestaña: "Solicitudes"
4. Agregar encabezados (fila 1):
   - A: ID Solicitud
   - B: Fecha
   - C: Hora
   - D: Teléfono
   - E: Nombre solicitante
   - F: Para cuándo
   - G: Obra/Ubicación
   - H: Detalle materiales
   - I: Estado
   - J: Timestamp ISO

5. Compartir con Service Account:
   - Copiar email de Service Account (ej: `thermowall-bot@project.iam.gserviceaccount.com`)
   - Click en **Share** en la hoja
   - Pegar email y dar acceso de editor

6. Copiar ID de la hoja:
   - De la URL: `https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit`
   - Guardar: `GOOGLE_SHEET_ID`

### Paso 4: Guardar Credenciales

1. Colocar archivo JSON descargado en: `credentials/google-service-account.json`
2. Actualizar `.env`:
   ```
   GOOGLE_CREDENTIALS_PATH=./credentials/google-service-account.json
   GOOGLE_SHEET_ID=<ID_COPIADO>
   GOOGLE_SERVICE_ACCOUNT_EMAIL=thermowall-bot@project.iam.gserviceaccount.com
   ```

---

## 4. Instalación Local

### Paso 1: Clonar Repositorio

```bash
git clone <repositorio>
cd thermowall-whatsapp-sheets
```

### Paso 2: Crear Entorno Virtual

```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar Variables de Entorno

```bash
cp .env.example .env
# Editar .env con valores reales
nano .env
```

Valores mínimos requeridos:
```
WHATSAPP_VERIFY_TOKEN=tu_token_secreto
WHATSAPP_ACCESS_TOKEN=EAABsbCS1iHgBAxxxxxx
WHATSAPP_PHONE_NUMBER_ID=1234567890123456
WHATSAPP_BUSINESS_ACCOUNT_ID=1234567890123456
GOOGLE_SHEET_ID=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t
REDIS_HOST=localhost
REDIS_PORT=6379
```

### Paso 5: Iniciar Redis

```bash
# En terminal separada
redis-server
```

### Paso 6: Ejecutar Aplicación

```bash
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

La aplicación estará disponible en: `http://localhost:8000`

---

## 5. Testing Local con ngrok

### Paso 1: Instalar ngrok

```bash
# Descargar desde https://ngrok.com/download
# O instalar con brew (macOS)
brew install ngrok
```

### Paso 2: Exponer Aplicación

```bash
# En terminal separada
ngrok http 8000
```

Copiar URL pública (ej: `https://abc123.ngrok.io`)

### Paso 3: Actualizar Webhook en Meta

1. En Meta Developers > WhatsApp > Configuration
2. Actualizar **Callback URL**:
   ```
   https://abc123.ngrok.io/webhook/whatsapp
   ```

### Paso 4: Probar Webhook

```bash
# Enviar mensaje de prueba desde WhatsApp
# Verificar logs en terminal de la aplicación
```

---

## 6. Despliegue en Producción

### Opción A: Heroku

```bash
# Instalar Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Login
heroku login

# Crear aplicación
heroku create thermowall-whatsapp

# Agregar Redis
heroku addons:create heroku-redis:premium-0

# Configurar variables de entorno
heroku config:set WHATSAPP_VERIFY_TOKEN=...
heroku config:set WHATSAPP_ACCESS_TOKEN=...
# ... (todas las variables)

# Desplegar
git push heroku main

# Ver logs
heroku logs --tail
```

### Opción B: AWS EC2

```bash
# 1. Crear instancia EC2 (Ubuntu 22.04)
# 2. Conectar por SSH
# 3. Instalar dependencias
sudo apt update
sudo apt install -y python3.11 python3-pip redis-server

# 4. Clonar repositorio
git clone <repositorio>
cd thermowall-whatsapp-sheets

# 5. Instalar dependencias Python
pip install -r requirements.txt

# 6. Configurar .env
nano .env

# 7. Iniciar con systemd
sudo nano /etc/systemd/system/thermowall.service
```

**Contenido de thermowall.service:**
```ini
[Unit]
Description=Thermowall WhatsApp API
After=network.target

[Service]
Type=notify
User=ubuntu
WorkingDirectory=/home/ubuntu/thermowall-whatsapp-sheets
ExecStart=/usr/bin/python3 -m uvicorn src.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Iniciar servicio
sudo systemctl start thermowall
sudo systemctl enable thermowall

# Ver estado
sudo systemctl status thermowall
```

### Opción C: Docker

```bash
# Construir imagen
docker build -f docker/Dockerfile -t thermowall:latest .

# Ejecutar contenedor
docker run -d \
  -p 8000:8000 \
  -e WHATSAPP_VERIFY_TOKEN=... \
  -e WHATSAPP_ACCESS_TOKEN=... \
  # ... (todas las variables)
  thermowall:latest

# Con Docker Compose
docker-compose -f docker/docker-compose.yml up -d
```

---

## 7. Configuración de Dominio y SSL

### Con Nginx (Reverse Proxy)

```bash
# Instalar Nginx
sudo apt install -y nginx

# Crear configuración
sudo nano /etc/nginx/sites-available/thermowall
```

**Contenido:**
```nginx
server {
    listen 80;
    server_name tu-dominio.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Habilitar sitio
sudo ln -s /etc/nginx/sites-available/thermowall /etc/nginx/sites-enabled/

# Verificar configuración
sudo nginx -t

# Reiniciar Nginx
sudo systemctl restart nginx
```

### SSL con Let's Encrypt

```bash
# Instalar Certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtener certificado
sudo certbot --nginx -d tu-dominio.com

# Renovación automática
sudo systemctl enable certbot.timer
```

---

## 8. Monitoreo y Logs

### Ver Logs

```bash
# Aplicación
tail -f logs/app.log

# Systemd
sudo journalctl -u thermowall -f

# Docker
docker logs -f <container_id>
```

### Health Check

```bash
curl http://localhost:8000/health
```

Respuesta esperada:
```json
{
  "status": "ok",
  "environment": "production",
  "redis": true,
  "whatsapp": true,
  "sheets": true
}
```

---

## 9. Troubleshooting

### Error: "Redis connection refused"
- Verificar que Redis está corriendo: `redis-cli ping`
- Verificar variables de entorno: `REDIS_HOST`, `REDIS_PORT`

### Error: "Invalid signature"
- Verificar `WHATSAPP_VERIFY_TOKEN` coincide en Meta y `.env`
- Verificar que el webhook recibe el header `X-Hub-Signature`

### Error: "Google Sheets permission denied"
- Verificar que el archivo JSON está en la ruta correcta
- Verificar que la hoja fue compartida con el email de Service Account
- Verificar permisos en Google Cloud Console

### Error: "WhatsApp API error 400"
- Verificar formato del número de teléfono (debe ser E.164)
- Verificar que el número está verificado en Meta

---

## 10. Checklist de Despliegue

- [ ] Credenciales de WhatsApp configuradas
- [ ] Google Sheets API habilitada y credenciales descargadas
- [ ] Archivo `.env` completado con todos los valores
- [ ] Redis corriendo y accesible
- [ ] Aplicación inicia sin errores
- [ ] Health check retorna status "ok"
- [ ] Webhook verificado en Meta
- [ ] Prueba de mensaje recibido y procesado
- [ ] Datos guardados en Google Sheets
- [ ] Dominio configurado con SSL
- [ ] Logs configurados y monitoreados
- [ ] Backups de Google Sheets configurados

---

## 11. Mejoras Futuras

- Implementar base de datos (PostgreSQL) para auditoría
- Agregar autenticación en endpoints administrativos
- Implementar rate limiting por usuario
- Agregar notificaciones a grupo interno (Slack/Teams)
- Crear dashboard de monitoreo
- Implementar reintentos automáticos con exponential backoff
- Agregar soporte para múltiples idiomas
