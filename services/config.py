import os
from dotenv import load_dotenv

load_dotenv()


def _get_secret(name: str, default: str = "") -> str:
    try:
        import streamlit as st
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass

    return os.getenv(name, default)


AWS_ACCESS_KEY_ID = _get_secret("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = _get_secret("AWS_SECRET_ACCESS_KEY")
AWS_DEFAULT_REGION = _get_secret("AWS_DEFAULT_REGION", "us-east-1")
BEDROCK_MODEL_ID = _get_secret("BEDROCK_MODEL_ID")

DB_HOST = _get_secret("DB_HOST")
DB_PORT = _get_secret("DB_PORT", "5432")
DB_NAME = _get_secret("DB_NAME")
DB_USER = _get_secret("DB_USER")
DB_PASSWORD = _get_secret("DB_PASSWORD")