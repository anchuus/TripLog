from datetime import datetime, timedelta
from functools import reduce
from src.trip_manager import get_itinerary, get_trip_by_id

# ---- Фильтры (функции высшего порядка) -----------------------
def create_country_filter(country):
    """Замыкание: возвращает лямбда-функцию для фильтрации поездок по стране."""
    return lambda trip: country.lower() in trip['location'].lower()

def filter_trips_by_type(trips, trip_type):
    """Использует filter для отбора поездок по типу."""
    return list(filter(lambda t: t['trip_type'].lower() == trip_type.lower(), trips))

def filter_trips_by_year(trips, year):
    """Фильтрует поездки по году начала."""
    return list(filter(lambda t: t['start_date'].startswith(str(year)), trips))

# ---- Статистика ----------------------------------------------
def compute_duration(start_date, end_date):
    """Возвращает количество дней между датами (включительно)."""
    delta = datetime.strptime(end_date, '%Y-%m-%d') - datetime.strptime(start_date, '%Y-%m-%d')
    return delta.days + 1

def get_yearly_summary(trips, year):
    """
    Возвращает словарь:
        count, total_days, avg_budget, overspend_saved (разница budget-actual).
    """
    year_trips = filter_trips_by_year(trips, year)
    if not year_trips:
        return {'count': 0, 'total_days': 0, 'avg_budget': 0.0, 'overspend_saved': 0.0}

    count = len(year_trips)
    total_days = sum(compute_duration(t['start_date'], t['end_date']) for t in year_trips)
    avg_budget = sum(t['budget'] for t in year_trips) / count
    # Суммарная разница (положительная = экономия, отрицательная = перерасход)
    diff_sum = sum((t['budget'] - (t['actual_cost'] or 0.0)) for t in year_trips)
    return {
        'count': count,
        'total_days': total_days,
        'avg_budget': round(avg_budget, 2),
        'overspend_saved': round(diff_sum, 2)
    }

# ---- Визуализация маршрута ------------------------------------
def visualize_route(trip_id):
    """
    Возвращает строку текстовой визуализации маршрута:
    [Место1] —(транспорт)—> [Место2] — ...
    Если этапов нет, возвращает строку-пояснение.
    """
    itinerary = get_itinerary(trip_id)
    if not itinerary:
        return "Нет этапов маршрута для этой поездки."

    # Извлекаем из leg_name предполагаемые города (можно парсить, но для простоты используем leg_name)
    # ТЗ: leg_name может быть вида "Тбилиси → Казбеги". Разделим по стрелке или просто возьмём название.
    # Лучше сделать простой вариант: берём leg_name как есть.
    parts = []
    for item in itinerary:
        parts.append(f"[{item['leg_name']}] —({item['transport']})—>")
    # Убираем последнюю стрелку
    result = ' '.join(parts).rstrip('—>')
    return result

# ---- Рекомендация ---------------------------------------------
def get_personal_recommendation(trips):
    """
    Анализирует все поездки и даёт совет:
    - Определяет самую частую страну (по location)
    - Определяет самый частый сезон (по start_date)
    - Формирует фразу: "Вы часто путешествуете в {страну} {сезон} — добавьте {новое место}."
    """
    if not trips:
        return "Нет данных для рекомендации. Добавьте хотя бы одну поездку."

    # Подсчёт стран
    country_count = {}
    season_count = {'spring': 0, 'summer': 0, 'autumn': 0, 'winter': 0}

    for trip in trips:
        # Извлекаем страну: location может быть "Грузия, Тбилиси" или "Италия". Возьмём первое слово до запятой.
        loc = trip['location'].split(',')[0].strip()
        country_count[loc] = country_count.get(loc, 0) + 1

        # Определяем сезон по start_date
        month = int(trip['start_date'].split('-')[1])
        if month in [3, 4, 5]:
            season = 'spring'
        elif month in [6, 7, 8]:
            season = 'summer'
        elif month in [9, 10, 11]:
            season = 'autumn'
        else:
            season = 'winter'
        season_count[season] += 1

    if not country_count:
        return "Нет данных о странах."

    most_common_country = max(country_count.items(), key=lambda x: x[1])[0]
    most_common_season = max(season_count.items(), key=lambda x: x[1])[0]

    season_names = {'spring': 'весной', 'summer': 'летом', 'autumn': 'осенью', 'winter': 'зимой'}
    season_text = season_names.get(most_common_season, '')

    # Предлагаем новое место (можно расширить словарём, для демо — просто уникальное название)
    suggestions = {
        'Грузия': 'Сванетию',
        'Италия': 'Тоскану',
        'Франция': 'Прованс',
        'Россия': 'Алтай',
        'Испания': 'Андалусию',
    }
    new_place = suggestions.get(most_common_country, 'новое направление')

    return f"Вы часто путешествуете в {most_common_country} {season_text} — почему бы не добавить {new_place} в следующий маршрут?"