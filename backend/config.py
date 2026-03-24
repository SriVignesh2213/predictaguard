"""
PredictaGuard 2.0 — Configuration via pydantic-settings + .env
"""
from pydantic_settings import BaseSettings
from pydantic import Field
import os

class Settings(BaseSettings):
    # Twilio
    twilio_account_sid: str = Field(default="", alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str = Field(default="", alias="TWILIO_AUTH_TOKEN")
    twilio_from_number: str = Field(default="", alias="TWILIO_FROM_NUMBER")
    alert_to_number: str = Field(default="", alias="ALERT_TO_NUMBER")

    # SMTP / Gmail
    smtp_host: str = Field(default="smtp.gmail.com", alias="SMTP_HOST")
    smtp_port: int = Field(default=587, alias="SMTP_PORT")
    smtp_user: str = Field(default="", alias="SMTP_USER")
    smtp_pass: str = Field(default="", alias="SMTP_PASS")
    alert_email: str = Field(default="", alias="ALERT_EMAIL")

    # ML / App
    failure_threshold: float = Field(default=0.70, alias="FAILURE_THRESHOLD")
    model_dir: str = Field(default="backend/ml/saved_models", alias="MODEL_DIR")
    default_domain: str = Field(default="screw", alias="DEFAULT_DOMAIN")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
        "populate_by_name": True,
    }

settings = Settings()
