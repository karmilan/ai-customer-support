from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Customer Support API"
    environment: str = "development"
    database_url: str = (
        "postgresql+psycopg://support_user:support_password"
        "@localhost:5432/support_platform"
    )
    cors_origins: list[str] = ["http://localhost:5173"]
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    demo_admin_email: str = "admin@support.com"
    demo_admin_password: str
    demo_agent_email: str = "agent@support.com"
    demo_agent_password: str
    demo_agent_department: str = "General Support"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

