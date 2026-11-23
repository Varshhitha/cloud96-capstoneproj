"""
Application configuration for CLOUD-96 backend.
Strictly validated at startup using pydantic-settings.
"""
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CLOUD-96 Self-Healing Service Catalogue"
    app_version: str = "1.0.0"
    debug: bool = False
    database_url: str = "sqlite:///./cloud96.db"
    
    # Ingestion directories (defaults to dev partition)
    manifests_dir: str = "fixtures/dev/raw_manifests"
    gitlogs_dir: str = "fixtures/dev/raw_git_logs"
    codeowners_dir: str = "fixtures/dev/raw_codeowners"
    catalog_info_dir: str = "fixtures/dev/raw_catalog_info"
    telemetry_file: str = "fixtures/dev/telemetry_180d.json"
    
    # Directory service connection
    directory_service_url: str = "http://localhost:8001"
    directory_timeout_seconds: float = 2.0
    directory_cache_ttl_seconds: int = 300
    circuit_breaker_failure_threshold: int = 3

    # Security
    api_key_secret: str = "cloud96-dev-secret-key-change-in-prod"
    admin_api_key: str = "admin-secret-token"

    model_config = SettingsConfigDict(env_prefix="CLOUD96_", env_file=".env", extra="ignore")


settings = Settings()
