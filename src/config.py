"""
Конфигурация подключения к СУБД. Загружает параметры из .env
"""
import os
from dotenv import load_dotenv

load_dotenv()  # Ищет .env в корне проекта

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 5432)),
    "dbname": os.getenv("DB_NAME", "timetracking_db"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD"),
}