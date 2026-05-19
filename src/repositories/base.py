"""
Базовый репозиторий. Изолирует SQL от UI. Обрабатывает транзакции и ошибки.
"""
from src.db import DatabaseConnection
from psycopg2 import IntegrityError, DatabaseError
import logging

class BaseRepository:
    def __init__(self):
        self.db = DatabaseConnection()

    def _execute(self, query, params=None, fetch=True, fetchone=False):
        cursor = self.db.get_cursor()
        try:
            cursor.execute(query, params or ())
            if fetchone: return cursor.fetchone()
            if fetch: return cursor.fetchall()
            self.db.commit()
            return None
        except IntegrityError as e:
            self.db.rollback()
            logging.error(f"🚫 Ошибка целостности: {e}")
            raise ValueError("Нарушено ограничение уникальности или FK.") from e
        except DatabaseError as e:
            self.db.rollback()
            logging.error(f"💥 Ошибка СУБД: {e}")
            raise RuntimeError("Внутренняя ошибка базы данных.") from e
        finally:
            cursor.close()