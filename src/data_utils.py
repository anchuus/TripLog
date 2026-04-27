import json
import csv
import zipfile
import shutil
import sqlite3
from pathlib import Path
from datetime import datetime
from src.config import DB_PATH, BACKUP_DIR
from src.logger_setup import logger
from src.trip_manager import get_all_trips, get_itinerary
from src.db import get_db_connection

# ---- Резервное копирование ------------------------------------
def backup_database():
    """Создаёт копию БД в папке backups/ с временной меткой."""
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = BACKUP_DIR / f'backup_{timestamp}.sqlite'
        shutil.copy2(DB_PATH, backup_file)
        logger.info(f"Создана резервная копия БД: {backup_file}")
    except Exception as e:
        logger.error(f"Ошибка создания бэкапа БД: {e}")

# ---- Экспорт в ZIP -------------------------------------------
def export_to_zip(zip_path):
    """
    Экспортирует в ZIP:
        - data.json (все поездки + маршруты)
        - trips.csv (основная информация о поездках)
        - backup_db.sqlite (копия БД)
    """
    try:
        trips = get_all_trips()
        # Подготавливаем полные данные для JSON
        export_data = []
        for trip in trips:
            trip_copy = dict(trip)
            trip_copy['itinerary'] = get_itinerary(trip['id'])
            export_data.append(trip_copy)

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            # JSON
            json_data = json.dumps(export_data, ensure_ascii=False, indent=2)
            zf.writestr('data.json', json_data.encode('utf-8'))

            # CSV: создаём строку с содержимым и записываем через writestr
            csv_fields = ['id', 'title', 'start_date', 'end_date', 'budget', 'status']
            import io
            csv_buffer = io.StringIO()
            writer = csv.DictWriter(csv_buffer, fieldnames=csv_fields)
            writer.writeheader()
            for trip in trips:
                writer.writerow({f: trip.get(f, '') for f in csv_fields})
            zf.writestr('trips.csv', csv_buffer.getvalue().encode('utf-8'))

            # Копия БД
            zf.write(DB_PATH, arcname='backup_db.sqlite')

        logger.info(f"Экспорт завершён: {zip_path}")
        print(f"Данные успешно экспортированы в {zip_path}")
    except Exception as e:
        logger.error(f"Ошибка экспорта в ZIP: {e}")
        raise

# ---- Импорт из ZIP -------------------------------------------
def import_from_zip(zip_path):
    """
    Восстанавливает БД из ZIP-архива, созданного функцией export_to_zip.
    Перезаписывает текущие таблицы данными из JSON.
    """
    try:
        with zipfile.ZipFile(zip_path, 'r') as zf:
            # Читаем JSON
            json_content = zf.read('data.json').decode('utf-8')
            trips_data = json.loads(json_content)

        # Очищаем существующие таблицы
        with get_db_connection() as conn:
            conn.execute('DELETE FROM itinerary')
            conn.execute('DELETE FROM trips')
            conn.commit()

        # Восстанавливаем поездки и маршруты
        for trip in trips_data:
            # Извлекаем itinerary отдельно, чтобы не вставлять как поле
            itinerary_items = trip.pop('itinerary', [])
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO trips
                    (id, title, trip_type, location, start_date, end_date, budget, actual_cost, status, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    trip['id'], trip['title'], trip['trip_type'], trip['location'],
                    trip['start_date'], trip['end_date'], trip['budget'],
                    trip.get('actual_cost'), trip['status'], trip.get('notes')
                ))
                # Восстанавливаем маршруты
                for item in itinerary_items:
                    cursor.execute('''
                        INSERT INTO itinerary
                        (id, trip_id, leg_name, date, transport, description)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        item['id'], item['trip_id'], item['leg_name'],
                        item['date'], item['transport'], item.get('description')
                    ))
                conn.commit()

        logger.info(f"Импорт из {zip_path} выполнен успешно")
        print("Данные восстановлены из архива.")
        backup_database()   # автоматический бэкап после импорта
    except Exception as e:
        logger.error(f"Ошибка импорта из ZIP: {e}")
        raise