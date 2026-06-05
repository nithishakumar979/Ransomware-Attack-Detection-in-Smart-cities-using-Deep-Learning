
import os
import sys
import logging
from pydantic import BaseSettings, Field

class SOCSettings(BaseSettings):
   
    ENV: str = Field(default="development", env="ENV")
    DEBUG_MODE: bool = Field(default=True, env="DEBUG")
    
    
    AI_CONFIDENCE_THRESHOLD: float = Field(default=85.0, env="AI_CONFIDENCE_THRESHOLD")
    LSTM_BATCH_SIZE: int = Field(default=128, env="LSTM_BATCH_SIZE")
    ACTIVE_MODEL_PATH: str = Field(default="/models/v9_production.pt", env="ACTIVE_MODEL_PATH")
    
    
    DB_CONNECTION_STRING: str = Field(default="sqlite:///./memory.db", env="DB_CONNECTION_STRING")
    MQTT_BROKER_URL: str = Field(default="mqtt://core-broker.city.local:1883", env="MQTT_BROKER_URL")
    KAFKA_TELEMETRY_TOPIC: str = Field(default="soc.telemetry.raw", env="KAFKA_TELEMETRY_TOPIC")
    
    
    JWT_SECRET_KEY: str = Field(default="super_secret_dev_key_change_in_prod", env="JWT_SECRET")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")
    
    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'


settings = SOCSettings()

def setup_logging() -> logging.Logger:
    """
    Configures an enterprise-grade structured logger for the application.
    Outputs clean format for SIEM (Security Information and Event Management) tools.
    """
    logger = logging.getLogger("aegis_soc")
    
    # Prevent adding handlers multiple times if imported in multiple files
    if not logger.handlers:
        logger.setLevel(logging.DEBUG if settings.DEBUG_MODE else logging.INFO)
        
        # Standard console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG if settings.DEBUG_MODE else logging.INFO)
        
        # Formatter resembling standard server logs
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | [%(filename)s:%(lineno)d] | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        
        logger.info(f"AEGIS.OS Logging Initialized. Environment: {settings.ENV.upper()}")
        
    return logger