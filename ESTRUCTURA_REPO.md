# Estructura del Repositorio

```
thermowall-whatsapp-sheets/
│
├── README.md                          # Documentación principal
├── ARQUITECTURA.md                    # Diagrama y explicación de arquitectura
├── STATE_MACHINE.md                   # Especificación de máquina de estados
├── DEPLOYMENT.md                      # Guía de despliegue
├── TEST_CASES.md                      # Casos de prueba
│
├── .env.example                       # Variables de entorno (ejemplo)
├── .env                               # Variables de entorno (NO COMMITEAR)
├── .gitignore                         # Archivos a ignorar en git
│
├── requirements.txt                   # Dependencias Python
├── pyproject.toml                     # Configuración del proyecto
│
├── src/
│   ├── __init__.py
│   ├── main.py                        # Punto de entrada (FastAPI app)
│   ├── config.py                      # Configuración y variables de entorno
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── ticket.py                  # Modelo de datos del ticket
│   │   ├── whatsapp_event.py          # Modelo de evento de WhatsApp
│   │   └── google_sheet.py            # Modelo de fila en Google Sheets
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── state_manager.py           # Máquina de estados
│   │   ├── redis_service.py           # Servicio de Redis
│   │   ├── whatsapp_client.py         # Cliente de WhatsApp API
│   │   ├── google_sheets_service.py   # Servicio de Google Sheets
│   │   ├── validation_service.py      # Validaciones
│   │   └── logger_service.py          # Logging
│   │
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── webhook_handler.py         # Manejador de webhook
│   │   └── message_handler.py         # Procesamiento de mensajes
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── phone_utils.py             # Normalización de teléfono
│   │   ├── date_utils.py              # Parseo de fecha/hora
│   │   ├── crypto_utils.py            # Verificación de firma HMAC
│   │   └── id_generator.py            # Generación de ID único
│   │
│   ├── constants/
│   │   ├── __init__.py
│   │   ├── states.py                  # Constantes de estados
│   │   ├── messages.py                # Mensajes del sistema
│   │   └── validation_rules.py        # Reglas de validación
│   │
│   └── exceptions/
│       ├── __init__.py
│       └── custom_exceptions.py       # Excepciones personalizadas
│
├── tests/
│   ├── __init__.py
│   ├── test_state_manager.py          # Tests de máquina de estados
│   ├── test_webhook_handler.py        # Tests de webhook
│   ├── test_validation.py             # Tests de validaciones
│   ├── test_google_sheets.py          # Tests de integración con Sheets
│   ├── test_whatsapp_client.py        # Tests de cliente WhatsApp
│   └── fixtures/
│       ├── __init__.py
│       ├── sample_webhooks.py         # Ejemplos de webhooks
│       └── mock_data.py               # Datos mock para tests
│
├── credentials/
│   ├── .gitignore                     # Ignorar archivos de credenciales
│   └── google-service-account.json    # Credenciales de Google (NO COMMITEAR)
│
├── logs/
│   ├── .gitignore                     # Ignorar archivos de log
│   └── app.log                        # Archivo de log (generado en runtime)
│
├── scripts/
│   ├── setup.sh                       # Script de configuración inicial
│   ├── run_local.sh                   # Script para ejecutar localmente
│   ├── run_docker.sh                  # Script para ejecutar con Docker
│   └── test_webhook.py                # Script para probar webhook con curl
│
├── docker/
│   ├── Dockerfile                     # Dockerfile para containerización
│   └── docker-compose.yml             # Docker Compose para desarrollo
│
└── docs/
    ├── API.md                         # Documentación de API
    ├── TROUBLESHOOTING.md             # Guía de resolución de problemas
    └── EXAMPLES.md                    # Ejemplos de uso
```

## Descripción de Carpetas

| Carpeta | Propósito |
|---------|-----------|
| `src/` | Código fuente principal de la aplicación |
| `src/models/` | Modelos de datos (Pydantic) |
| `src/services/` | Lógica de negocio (State Manager, Redis, APIs) |
| `src/handlers/` | Manejadores de eventos (webhook, mensajes) |
| `src/utils/` | Funciones utilitarias (validación, parseo, etc.) |
| `src/constants/` | Constantes y configuraciones |
| `src/exceptions/` | Excepciones personalizadas |
| `tests/` | Tests unitarios e integración |
| `credentials/` | Archivos de credenciales (NO COMMITEAR) |
| `logs/` | Archivos de log (generados en runtime) |
| `scripts/` | Scripts de utilidad (setup, run, test) |
| `docker/` | Archivos Docker para containerización |
| `docs/` | Documentación adicional |

## Archivos Clave

### Configuración
- `.env.example`: Plantilla de variables de entorno
- `pyproject.toml`: Metadatos del proyecto y dependencias
- `requirements.txt`: Dependencias Python

### Código Principal
- `src/main.py`: Aplicación FastAPI
- `src/services/state_manager.py`: Máquina de estados
- `src/handlers/webhook_handler.py`: Manejo de webhooks

### Documentación
- `README.md`: Guía de inicio rápido
- `ARQUITECTURA.md`: Diseño de la solución
- `STATE_MACHINE.md`: Especificación de estados
- `DEPLOYMENT.md`: Instrucciones de despliegue
- `TEST_CASES.md`: Casos de prueba

## Convenciones de Código

- **Nombres de archivos**: snake_case
- **Nombres de clases**: PascalCase
- **Nombres de funciones/variables**: snake_case
- **Constantes**: UPPER_SNAKE_CASE
- **Imports**: Organizados en orden (stdlib, third-party, local)
- **Docstrings**: Formato Google
- **Type hints**: Obligatorios en todas las funciones

## Archivos a Ignorar (.gitignore)

```
# Variables de entorno
.env
.env.local
.env.*.local

# Credenciales
credentials/google-service-account.json
credentials/*.json

# Logs
logs/
*.log

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
ENV/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Testing
.pytest_cache/
.coverage
htmlcov/

# Docker
.dockerignore
```

## Dependencias Principales

```
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
redis==5.0.1
google-auth==2.25.2
google-auth-oauthlib==1.2.0
google-auth-httplib2==0.2.0
google-api-python-client==2.107.0
requests==2.31.0
python-dotenv==1.0.0
pydantic-settings==2.1.0
```

## Scripts de Utilidad

### `setup.sh`
Configura el entorno inicial (instala dependencias, crea directorios, etc.)

### `run_local.sh`
Ejecuta la aplicación en modo desarrollo local

### `run_docker.sh`
Construye y ejecuta la aplicación en Docker

### `test_webhook.py`
Script para simular webhooks y probar la aplicación localmente
