import sqlite3
from datetime import datetime
from src.db import get_db_connection
from src.logger_setup import logger

# ---- Поездки -------------------------------------------------
def create_trip(title, trip_type, location, start_date, end_date, budget, actual_cost=None, status='planned', notes=''):
    """Добавляет новую поездку в БД. Возвращает ID созданной записи."""
    try:
        datetime.strptime(start_date, '%Y-%m-%d')
        datetime.strptime(end_date, '%Y-%m-%d')
        if actual_cost is None:
            actual_cost = 0.0
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO trips (title, trip_type, location, start_date, end_date, budget, actual_cost, status, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (title, trip_type, location, start_date, end_date, budget, actual_cost, status, notes))
            conn.commit()
            trip_id = cursor.lastrowid
            logger.info(f"Создана поездка: {title} (id={trip_id})")
            # Локальный импорт, чтобы избежать цикла
            from src.data_utils import backup_database
            backup_database()
            return trip_id
    except Exception as e:
        logger.error(f"Ошибка создания поездки: {e}")
        raise

def get_all_trips():
    """Возвращает список всех поездок в виде словарей."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM trips ORDER BY start_date DESC')
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def get_trip_by_id(trip_id):
    """Возвращает одну поездку по ID или None."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM trips WHERE id = ?', (trip_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def update_trip(trip_id, **kwargs):
    """Обновляет указанные поля поездки."""
    allowed = ['title', 'trip_type', 'location', 'start_date', 'end_date', 'budget', 'actual_cost', 'status', 'notes']
    updates = {k: v for k, v in kwargs.items() if k in allowed and v is not None}
    if not updates:
        return
    set_clause = ', '.join(f"{key} = ?" for key in updates)
    values = list(updates.values()) + [trip_id]
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(f'UPDATE trips SET {set_clause} WHERE id = ?', values)
        conn.commit()
        logger.info(f"Обновлена поездка id={trip_id}, поля: {', '.join(updates.keys())}")
        from src.data_utils import backup_database
        backup_database()

def delete_trip(trip_id):
    """Удаляет поездку и все связанные этапы маршрута."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM trips WHERE id = ?', (trip_id,))
        conn.commit()
        logger.info(f"Удалена поездка id={trip_id}")
        from src.data_utils import backup_database
        backup_database()

# ---- Маршруты -------------------------------------------------
def add_itinerary_item(trip_id, leg_name, date, transport, description=''):
    """Добавляет этап маршрута к поездке."""
    try:
        datetime.strptime(date, '%Y-%m-%d')
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO itinerary (trip_id, leg_name, date, transport, description)
                VALUES (?, ?, ?, ?, ?)
            ''', (trip_id, leg_name, date, transport, description))
            conn.commit()
            logger.info(f"Добавлен этап '{leg_name}' к поездке id={trip_id}")
            from src.data_utils import backup_database
            backup_database()
            return cursor.lastrowid
    except Exception as e:
        logger.error(f"Ошибка добавления этапа: {e}")
        raise

def get_itinerary(trip_id):
    """Возвращает список этапов маршрута для поездки, отсортированных по дате."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM itinerary WHERE trip_id = ? ORDER BY date', (trip_id,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def delete_itinerary_item(item_id):
    """Удаляет конкретный этап маршрута."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM itinerary WHERE id = ?', (item_id,))
        conn.commit()
        logger.info(f"Удалён этап маршрута id={item_id}")
        from src.data_utils import backup_database
        backup_database()