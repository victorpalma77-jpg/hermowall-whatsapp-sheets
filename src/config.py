"""
Configuración de la aplicación.

Carga variables de entorno desde archivo .env y proporciona
acceso centralizado a todas las configuraciones.
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic_settings import BaseSettings


# Cargar variables de entorno desde .env
env_file = Path(__file__).parent.parent / \".env\"
load_dotenv(dotenv_path=env_file, override=True)


class Settings(BaseSettings):
    \"\"\"Configuración de la aplicación.\"\"\"

    # ========================================================================
    # ENTORNO
    # ========================================================================
    environment: str = os.getenv(\"ENVIRONMENT\", \"development\")
    debug: bool = os.getenv(\"DEBUG\", \"true\").lower() == \"true\"

    # ========================================================================
    # SERVIDOR
    # ========================================================================
    host: str = os.getenv(\"HOST\", \"0.0.0.0\")
    port: int = int(os.getenv(\"PORT\", \"8000\"))
    log_level: str = os.getenv(\"LOG_LEVEL\", \"INFO\")

    # ========================================================================
    # REDIS
    # ========================================================================
    redis_host: str = os.getenv(\"REDIS_HOST\", \"localhost\")
    redis_port: int = int(os.getenv(\"REDIS_PORT\", \"6379\"))
    redis_db: int = int(os.getenv(\"REDIS_DB\", \"0\"))
    redis_password: Optional[str] = os.getenv(\"REDIS_PASSWORD\")
    ticket_ttl: int = int(os.getenv(\"TICKET_TTL\", \"600\"))

    @property
    def redis_url(self) -> str:
        \"\"\"Construir URL de conexión a Redis.\"\"\"
        if self.redis_password:
            return (
                f\"redis://:{self.redis_password}@{self.redis_host}:\"
                f\"{self.redis_port}/{self.redis_db}\"
            )
        return f\"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}\"

    # ========================================================================
    # WHATSAPP CLOUD API
    # ========================================================================
    whatsapp_verify_token: str = os.getenv(\"WHATSAPP_VERIFY_TOKEN\", \"\")
    whatsapp_access_token: str = os.getenv(\"WHATSAPP_ACCESS_TOKEN\", \"\")
    whatsapp_phone_number_id: str = os.getenv(\"WHATSAPP_PHONE_NUMBER_ID\", \"\")
    whatsapp_business_account_id: str = os.getenv(
        \"WHATSAPP_BUSINESS_ACCOUNT_ID\", \"\"
    )
    whatsapp_phone_number: str = os.getenv(\"WHATSAPP_PHONE_NUMBER\", \"\")

    @property
    def whatsapp_api_url(self) -> str:
        \"\"\"URL base de WhatsApp Cloud API.\"\"\"
        return (
            f\"https://graph.instagram.com/v18.0/{self.whatsapp_phone_number_id}\"
        )

    # ========================================================================
    # GOOGLE SHEETS API
    # ========================================================================
    google_credentials_path: str = os.getenv(
        \"GOOGLE_CREDENTIALS_PATH\", \"./credentials/google-service-account.json\"
    )
    google_sheet_id: str = os.getenv(\"GOOGLE_SHEET_ID\", \"\")
    google_sheet_name: str = os.getenv(\"GOOGLE_SHEET_NAME\", \"Solicitudes\")
    google_service_account_email: str = os.getenv(
        \"GOOGLE_SERVICE_ACCOUNT_EMAIL\", \"\"
    )

    # ========================================================================
    # SEGURIDAD
    # ========================================================================
    secret_key: str = os.getenv(
        \"SECRET_KEY\", \"dev-secret-key-change-in-production\"
    )
    allowed_origins: list[str] = (
        os.getenv(\"ALLOWED_ORIGINS\", \"http://localhost:3000\").split(\",\")
    )

    # ========================================================================
    # RATE LIMITING
    # ========================================================================
    rate_limit_requests: int = int(os.getenv(\"RATE_LIMIT_REQUESTS\", \"100\"))
    rate_limit_period: int = int(os.getenv(\"RATE_LIMIT_PERIOD\", \"3600\"))

    # ========================================================================
    # NOTIFICACIONES
    # ========================================================================
    admin_email: Optional[str] = os.getenv(\"ADMIN_EMAIL\")
    notification_webhook_url: Optional[str] = os.getenv(
        \"NOTIFICATION_WEBHOOK_URL\"
    )

    # ========================================================================
    # LOGGING
    # ========================================================================
    log_file_path: str = os.getenv(\"LOG_FILE_PATH\", \"./logs/app.log\")
    log_file_max_size: int = int(os.getenv(\"LOG_FILE_MAX_SIZE\", \"10\"))
    log_file_backup_count: int = int(os.getenv(\"LOG_FILE_BACKUP_COUNT\", \"5\"))

    # ========================================================================
    # DESARROLLO / TESTING
    # ========================================================================
    testing: bool = os.getenv(\"TESTING\", \"false\").lower() == \"true\"
    test_phone_number: Optional[str] = os.getenv(\"TEST_PHONE_NUMBER\")
    use_mock_sheets: bool = (
        os.getenv(\"USE_MOCK_SHEETS\", \"false\").lower() == \"true\"
    )
    use_mock_whatsapp: bool = (
        os.getenv(\"USE_MOCK_WHATSAPP\", \"false\").lower() == \"true\"
    )

    # ========================================================================
    # CARACTERÍSTICAS OPCIONALES
    # ========================================================================
    validate_material_format: bool = (
        os.getenv(\"VALIDATE_MATERIAL_FORMAT\", \"false\").lower() == \"true\"
    )
    auto_detect_location: bool = (
        os.getenv(\"AUTO_DETECT_LOCATION\", \"false\").lower() == \"true\"
    )
    enable_group_notifications: bool = (
        os.getenv(\"ENABLE_GROUP_NOTIFICATIONS\", \"false\").lower() == \"true\"
    )
    enable_quick_replies: bool = (
        os.getenv(\"ENABLE_QUICK_REPLIES\", \"false\").lower() == \"true\"
    )

    class Config:
        \"\"\"Configuración de Pydantic.\"\"\"
        env_file = \".env\"
        case_sensitive = False

    def validate_required_settings(self) -> None:
        \"\"\"Validar que todas las configuraciones requeridas estén presentes.\"\"\"
        required_fields = [
            \"whatsapp_verify_token\",
            \"whatsapp_access_token\",
            \"whatsapp_phone_number_id\",
            \"google_sheet_id\",
        ]

        missing_fields = [
            field
            for field in required_fields
            if not getattr(self, field, None)
        ]

        if missing_fields:
            raise ValueError(
                f\"Configuraciones requeridas faltantes: {', '.join(missing_fields)}\"
            )


# Instancia global de configuración
settings = Settings()

# Validar configuración en startup
if not settings.testing:
    settings.validate_required_settings()
