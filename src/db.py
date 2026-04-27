import sqlite3
from src.config import DB_PATH
from src.logger_setup import logger

def get_db_connection():
    """Возвращает соединение с БД, при необходимости создаёт её."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # доступ к колонкам по имени
    return conn

def init_db():
    """Создаёт таблицы trips и itinerary, если они не существуют."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                trip_type TEXT NOT NULL,
                location TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                budget REAL NOT NULL,
                actual_cost REAL,
                status TEXT NOT NULL,
                notes TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS itinerary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trip_id INTEGER NOT NULL,
                leg_name TEXT NOT NULL,
                date TEXT NOT NULL,
                transport TEXT NOT NULL,
                description TEXT,
                FOREIGN KEY (trip_id) REFERENCES trips (id) ON DELETE CASCADE
            )
        ''')
        conn.commit()
        logger.info("База данных инициализирована (таблицы созданы).")