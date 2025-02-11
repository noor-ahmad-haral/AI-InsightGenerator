from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    openai_api_key: str = os.getenv("OPENAI_API_KEY")
    app_env: str = os.getenv("APP_ENV", "dev")

    class Config:
        env_file = ".env" if os.path.exists(".env") else None
        extra = "ignore"

settings = Settings()





# from pydantic_settings import BaseSettings
# import os

# class Settings(BaseSettings):
#     anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY")
#     app_env: str = os.getenv("APP_ENV", "dev")
    
#     class Config:
#         env_file = ".env" if os.path.exists(".env") else None
#         extra = "ignore"

# settings = Settings()



