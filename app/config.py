from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "appsec-lens-aws"
    env: str = "dev"
    log_level: str = "INFO"

    postgres_dsn: str = "postgresql+psycopg2://appsec_lens_aws:appsec_lens_aws@postgres:5432/appsec_lens_aws"
    mongodb_uri: str = "mongodb://mongodb:27017"
    mongodb_db: str = "appsec_lens_aws_raw"

    sonatype_iq_base_url: str = "https://iq.example.com"
    sonatype_iq_token: str = ""
    polaris_base_url: str = "https://polaris.example.com"
    polaris_token: str = ""
    ghas_base_url: str = "https://api.github.com"
    ghas_token: str = ""
    cnapp_base_url: str = "https://cnapp.example.com"
    cnapp_token: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
