import os
from dotenv import load_dotenv

load_dotenv()


def get_env_variable(name: str, default: str = "") -> str:
    return os.getenv(name, default)


AWS_ACCESS_KEY_ID = get_env_variable("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = get_env_variable("AWS_SECRET_ACCESS_KEY")
AWS_DEFAULT_REGION = get_env_variable("AWS_DEFAULT_REGION", "us-east-1")
BEDROCK_MODEL_ID = get_env_variable("BEDROCK_MODEL_ID")

DB_HOST = get_env_variable("DB_HOST")
DB_PORT = get_env_variable("DB_PORT", "5432")
DB_NAME = get_env_variable("DB_NAME")
DB_USER = get_env_variable("DB_USER")
DB_PASSWORD = get_env_variable("DB_PASSWORD")