import sys
from pathlib import Path
from datetime import datetime

# Добавляем корень проекта в sys.path для импорта src
sys.path.append(str(Path(__file__).parent.parent))

from src.db import init_db
from src.trip_manager import (
    create_trip, get_all_trips, get_trip_by_id, update_trip, delete_trip,
    add_itinerary_item, get_itinerary, delete_itinerary_item
)
from src.analytics import (
    filter_trips_by_type, create_country_filter, filter_trips_by_year,
    get_yearly_summary, visualize_route, get_personal_recommendation
)
from src.data_utils import export_to_zip, import_from_zip, backup_database
from src.logger_setup import logger
# Feature branch demonstration
# Инициализация БД при старте
init_db()


def print_trips(trips, title="Список поездок"):
    """Выводит таблицу поездок в консоль."""
    if not trips:
        print("Нет поездок.")
        return
    print(f"\n{title}:")
    print("ID | Название | Тип | Локация | Даты | Бюджет | Статус")
    for t in trips:
        print(f"{t['id']} | {t['title']} | {t['trip_type']} | {t['location']} | "
              f"{t['start_date']} → {t['end_date']} | {t['budget']} | {t['status']}")


def add_trip_interactive():
    """Интерактивное создание поездки."""
    print("\n--- Добавление новой поездки ---")
    title = input("Название: ").strip()
    if not title:
        print("Название обязательно.")
        return
    trip_type = input("Тип (отпуск/бизнес/поход/посещение друзей): ").strip()
    location = input("Страна и город (через запятую): ").strip()
    start_date = input("Дата начала (YYYY-MM-DD): ").strip()
    end_date = input("Дата окончания (YYYY-MM-DD): ").strip()
    try:
        budget = float(input("Бюджет: ").strip())
    except ValueError:
        print("Неверное число. Бюджет установлен 0.")
        budget = 0.0
    actual_cost = input("Фактические расходы (оставьте пустым, если нет): ").strip()
    actual_cost = float(actual_cost) if actual_cost else None
    status = input("Статус (planned/in_progress/completed): ").strip()
    notes = input("Заметки: ").strip()

    try:
        create_trip(title, trip_type, location, start_date, end_date, budget, actual_cost, status, notes)
        print("Поездка добавлена!")
    except Exception as e:
        print(f"Ошибка: {e}")


def add_itinerary_interactive():
    """Добавление этапа маршрута к существующей поездке."""
    trip_id = input("ID поездки: ").strip()
    if not trip_id.isdigit():
        print("Неверный ID.")
        return
    trip = get_trip_by_id(int(trip_id))
    if not trip:
        print("Поездка не найдена.")
        return
    leg_name = input("Название этапа (например, 'Тбилиси → Казбеги'): ").strip()
    date = input("Дата (YYYY-MM-DD): ").strip()
    transport = input("Транспорт (авто/поезд/пешком/самолёт): ").strip()
    description = input("Описание: ").strip()
    try:
        add_itinerary_item(int(trip_id), leg_name, date, transport, description)
        print("Этап добавлен.")
    except Exception as e:
        print(f"Ошибка: {e}")


def analytics_menu():
    """Подменю аналитики."""
    trips = get_all_trips()
    if not trips:
        print("Нет данных для анализа.")
        return
    print("\n--- Аналитика ---")
    print("1. Фильтр по типу")
    print("2. Фильтр по стране")
    print("3. Фильтр по году")
    print("4. Статистика за год")
    print("5. Визуализация маршрута")
    print("6. Персональная рекомендация")
    choice = input("Выберите: ").strip()

    if choice == '1':
        ttype = input("Тип (отпуск/бизнес/поход/посещение друзей): ").strip()
        filtered = filter_trips_by_type(trips, ttype)
        print_trips(filtered, f"Поездки типа '{ttype}'")
    elif choice == '2':
        country = input("Название страны: ").strip()
        country_filter = create_country_filter(country)
        filtered = list(filter(country_filter, trips))
        print_trips(filtered, f"Поездки в/через {country}")
    elif choice == '3':
        year = input("Год (YYYY): ").strip()
        filtered = filter_trips_by_year(trips, year)
        print_trips(filtered, f"Поездки за {year} год")
    elif choice == '4':
        year = input("Год для сводки (YYYY): ").strip()
        summary = get_yearly_summary(trips, year)
        print(f"\nСводка за {year}:")
        print(f"  Количество поездок: {summary['count']}")
        print(f"  Общее количество дней в пути: {summary['total_days']}")
        print(f"  Средний бюджет: {summary['avg_budget']}")
        print(f"  Экономия/перерасход: {summary['overspend_saved']}")
    elif choice == '5':
        trip_id = input("ID поездки для визуализации маршрута: ").strip()
        if trip_id.isdigit():
            route = visualize_route(int(trip_id))
            print("\nМаршрут:\n", route)
        else:
            print("Неверный ID.")
    elif choice == '6':
        rec = get_personal_recommendation(trips)
        print("\nСовет:", rec)
    else:
        print("Неверный выбор.")


def main():
    while True:
        print("\n=== TripLog ===")
        print("1. Список всех поездок")
        print("2. Добавить поездку")
        print("3. Добавить этап маршрута")
        print("4. Редактировать/удалить поездку")
        print("5. Аналитика и статистика")
        print("6. Экспорт в ZIP")
        print("7. Импорт из ZIP")
        print("8. Создать резервную копию БД")
        print("0. Выход")
        choice = input("Выберите действие: ").strip()

        if choice == '1':
            trips = get_all_trips()
            print_trips(trips)
        elif choice == '2':
            add_trip_interactive()
        elif choice == '3':
            add_itinerary_interactive()
        elif choice == '4':
            trip_id = input("ID поездки для редактирования/удаления: ").strip()
            if not trip_id.isdigit():
                print("Неверный ID.")
                continue
            trip = get_trip_by_id(int(trip_id))
            if not trip:
                print("Поездка не найдена.")
                continue
            print("Текущие данные:", trip)
            action = input("Что сделать? (edit/delete): ").strip().lower()
            if action == 'delete':
                confirm = input("Удалить поездку и все этапы? (y/n): ").strip().lower()
                if confirm == 'y':
                    delete_trip(int(trip_id))
                    print("Поездка удалена.")
            elif action == 'edit':
                print("Оставьте поле пустым, чтобы не менять.")
                title = input(f"Название ({trip['title']}): ").strip()
                trip_type = input(f"Тип ({trip['trip_type']}): ").strip()
                location = input(f"Локация ({trip['location']}): ").strip()
                start_date = input(f"Дата начала ({trip['start_date']}): ").strip()
                end_date = input(f"Дата окончания ({trip['end_date']}): ").strip()
                budget = input(f"Бюджет ({trip['budget']}): ").strip()
                actual_cost = input(f"Факт. расходы ({trip['actual_cost']}): ").strip()
                status = input(f"Статус ({trip['status']}): ").strip()
                notes = input(f"Заметки ({trip['notes']}): ").strip()
                updates = {}
                if title: updates['title'] = title
                if trip_type: updates['trip_type'] = trip_type
                if location: updates['location'] = location
                if start_date: updates['start_date'] = start_date
                if end_date: updates['end_date'] = end_date
                if budget:
                    try:
                        updates['budget'] = float(budget)
                    except:
                        pass
                if actual_cost:
                    try:
                        updates['actual_cost'] = float(actual_cost)
                    except:
                        pass
                if status: updates['status'] = status
                if notes: updates['notes'] = notes
                if updates:
                    update_trip(int(trip_id), **updates)
                    print("Поездка обновлена.")
        elif choice == '5':
            analytics_menu()
        elif choice == '6':
            zip_name = input("Имя ZIP-файла (без расширения): ").strip()
            if not zip_name:
                zip_name = "trip_export"
            zip_path = Path(zip_name).with_suffix('.zip')
            export_to_zip(zip_path)
        elif choice == '7':
            zip_path = input("Путь к ZIP-файлу для импорта: ").strip()
            if Path(zip_path).exists():
                import_from_zip(zip_path)
            else:
                print("Файл не найден.")
        elif choice == '8':
            backup_database()
            print("Резервная копия создана.")
        elif choice == '0':
            print("До свидания!")
            break
        else:
            print("Неверный пункт.")


if __name__ == '__main__':
    main()
