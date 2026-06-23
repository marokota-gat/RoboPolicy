from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://robopolicy:changeme@localhost:5432/robopolicy"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    secret_key: str = "insecure-dev-secret-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    nexi_api_key: str = ""
    nexi_base_url: str = "https://stg-ta.nexigroup.com/api/phoenix-0.0"
    nexi_merchant_id: str = ""

    firebase_credentials_json: str = ""
    firebase_credentials_b64: str = ""

    external_agent_webhook_url: str = "http://localhost:8001/webhook"
    external_agent_api_key: str = ""

    redis_stream_outbound: str = "robopolicy:outbound"
    redis_stream_inbound: str = "robopolicy:inbound"
    redis_stream_consumer_group: str = "robopolicy-workers"

    environment: str = "development"
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:5173"


settings = Settings()
