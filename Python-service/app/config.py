"""Runtime configuration, loaded from environment variables / .env via Pydantic."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Field names map to env vars case-insensitively (NODE_API_URL -> node_api_url).
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Node.js backend the service consumes
    node_api_url: str = "http://localhost:5007"
    node_api_prefix: str = "/api/v1"

    # Credentials used to obtain auth cookies from the Node.js API
    service_email: str = "admin@school-admin.com"
    service_password: str = "3OU4zn3q6Zh9"

    # Outbound HTTP timeout (seconds)
    request_timeout: float = 15.0

    # Where this microservice listens
    service_host: str = "0.0.0.0"
    service_port: int = 8000

    # Comma-separated list of browser origins allowed to call this service (CORS)
    cors_origins: str = "http://localhost:5173"

    @property
    def node_base_url(self) -> str:
        return self.node_api_url.rstrip("/")

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
