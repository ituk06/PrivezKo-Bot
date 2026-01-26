from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    # Желательно использовать SecretStr, чтобы токен не печатался в логах
    bot_token: SecretStr
    
    # ДОБАВЬТЕ ЭТИ СТРОКИ:
    api_id: int    # Должен быть числом
    api_hash: str  # Должен быть строкой
    
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

config = Settings()