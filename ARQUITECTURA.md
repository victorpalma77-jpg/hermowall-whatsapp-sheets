# Arquitectura de Solución: WhatsApp + Google Sheets para Solicitudes de Materiales

## 1. Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USUARIOS (WhatsApp)                         │
│                    Trabajadores de Thermowall                       │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ Mensajes entrantes
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  WhatsApp Cloud API (Meta)                          │
│              Webhook: POST /webhook/whatsapp                        │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ Webhook POST
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    FastAPI Server (Python)                          │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Endpoint Webhook                                             │  │
│  │ - Verificación de firma (X-Hub-Signature)                   │  │
│  │ - Parseo de evento                                          │  │
│  │ - Enrutamiento a manejador de estado                        │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Máquina de Estados (State Manager)                          │  │
│  │ - START → ASK_NAME → ASK_WHEN → ASK_LOCATION               │  │
│  │ → COLLECT_MATERIALS → CONFIRM_SAVED                        │  │
│  │ - Manejo de CANCELAR, REINICIAR, EXPIRACIÓN                │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Cliente WhatsApp API (Envío de mensajes)                    │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Módulo Google Sheets (Escritura de registros)               │  │
│  └──────────────────────────────────────────────────────────────┘  │
└────────────┬────────────────────────────────────┬────────────────────┘
             │                                    │
             │ Lectura/Escritura de estado        │ Append row
             ▼                                    ▼
┌──────────────────────────┐        ┌──────────────────────────────┐
│      Redis (Estado)      │        │   Google Sheets API          │
│ ┌──────────────────────┐ │        │ ┌──────────────────────────┐ │
│ │ Clave: phone_state   │ │        │ │ Sheet: "Solicitudes"     │ │
│ │ Valor: JSON estado   │ │        │ │ Columnas: A-J            │ │
│ │ TTL: 10 minutos      │ │        │ │ Service Account Auth     │ │
│ └──────────────────────┘ │        │ └──────────────────────────┘ │
└──────────────────────────┘        └──────────────────────────────┘
```

## 2. Flujo de Datos

### Flujo Normal (Solicitud Completa)

```
1. Usuario envía mensaje a WhatsApp
   ↓
2. Webhook recibe evento (verificación de firma)
   ↓
3. Sistema consulta estado en Redis
   ├─ Si no existe → START (primer mensaje)
   └─ Si existe → continúa desde estado anterior
   ↓
4. Máquina de estados procesa el mensaje
   ├─ Valida entrada
   ├─ Actualiza datos del ticket
   ├─ Avanza a siguiente estado
   └─ Genera respuesta
   ↓
5. Sistema envía mensaje de respuesta por WhatsApp
   ↓
6. Si estado = CONFIRM_SAVED → Guardar en Google Sheets
   ↓
7. Actualizar estado en Redis (o eliminar si completado)
```

### Flujo de Expiración

```
1. Ticket iniciado hace 10 minutos
   ↓
2. Usuario envía mensaje (o no hay actividad)
   ↓
3. Sistema detecta expiración (timestamp > 10 min)
   ↓
4. Marcar como EXPIRADO
   ↓
5. Guardar en Sheets con Estado = EXPIRADO
   ↓
6. Enviar mensaje: "Se venció el tiempo..."
   ↓
7. Limpiar estado en Redis
   ↓
8. Próximo mensaje reinicia desde START
```

## 3. Justificación del Stack

### Opción Elegida: Python (FastAPI) + Redis + Google Sheets API

| Aspecto | Justificación |
|--------|---------------|
| **FastAPI** | Framework moderno, rápido, con validación automática de datos y documentación OpenAPI. Ideal para webhooks. |
| **Redis** | Base de datos en memoria perfecta para estado temporal de conversaciones. TTL automático para expiración de 10 min. |
| **Google Sheets API** | Integración nativa con Google Workspace. Fácil de auditar y compartir con equipos. No requiere infraestructura adicional. |
| **Python** | Ecosistema robusto para integración (google-auth, requests, pydantic). Fácil de mantener y escalar. |

### Alternativa (Node.js + Redis)

Sería igualmente válida, pero Python ofrece mejor manejo de tipos y validación con Pydantic.

## 4. Componentes Principales

### 4.1 Webhook Handler
- Recibe POST desde WhatsApp Cloud API
- Verifica firma HMAC (X-Hub-Signature)
- Extrae: phone, message_text, timestamp
- Delega a State Manager

### 4.2 State Manager
- Consulta estado actual en Redis
- Ejecuta lógica según máquina de estados
- Actualiza Redis con nuevo estado
- Retorna mensaje a enviar

### 4.3 WhatsApp Client
- Envía mensajes por WhatsApp Cloud API
- Maneja reintentos y errores
- Registra logs de envío

### 4.4 Google Sheets Module
- Autentica con Service Account
- Append row con datos de solicitud completada
- Genera ID único para solicitud

### 4.5 Utilities
- Parseo de teléfono (E.164)
- Normalización de fecha/hora
- Validación de entrada
- Generación de timestamps ISO

## 5. Seguridad

| Medida | Implementación |
|--------|----------------|
| **Verificación de Webhook** | Validar X-Hub-Signature con HMAC-SHA256 |
| **Variables Sensibles** | Archivo .env con VERIFY_TOKEN, PHONE_NUMBER_ID, ACCESS_TOKEN, GOOGLE_CREDENTIALS |
| **Service Account** | Credenciales JSON de Google con permisos mínimos (solo append a Sheet específica) |
| **Rate Limiting** | Opcional: limitar mensajes por usuario/minuto |
| **Logs** | Registrar eventos sin exponer datos sensibles |

## 6. Escalabilidad

- **Redis Cluster**: Si se requiere alta disponibilidad
- **Múltiples instancias FastAPI**: Detrás de load balancer
- **Google Sheets**: Considerar migración a Firestore si > 1000 solicitudes/día
- **Caché**: Precarga de lista de obras en memoria

## 7. Monitoreo

- Logs de eventos (entrada/salida)
- Métricas: solicitudes completadas, expiradas, canceladas
- Alertas: fallos de API, timeouts
- Dashboard: Solicitudes en tiempo real (opcional)
