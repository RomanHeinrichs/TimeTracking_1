"""
Управление соединением с PostgreSQL. Реализует пул/одиночку и транзакции.
"""
import psycopg2
from psycopg2 import OperationalError
import logging
from .config import DB_CONFIG

logging.basicConfig(level=logging.INFO, format='%(levelname)-8s %(message)s')

class DatabaseConnection:
    _instance = None
    conn = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.conn.autocommit = False  # Включаем ручной контроль транзакций
            logging.info("✅ Подключение к PostgreSQL успешно")
        except OperationalError as e:
            logging.error(f"❌ Ошибка подключения: {e}")
            raise RuntimeError("Проверьте .env и запущен ли PostgreSQL") from e

    def get_cursor(self):
        if self.conn is None or self.conn.closed:
            self.connect()
        return self.conn.cursor()

    def commit(self):
        if self.conn and not self.conn.closed:
            self.conn.commit()

    def rollback(self):
        if self.conn and not self.conn.closed:
            self.conn.rollback()

    def close(self):
        if self.conn and not self.conn.closed:
            self.conn.close()
            logging.info("🔌 Соединение закрыто")