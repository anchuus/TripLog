import os
from pathlib import Path
from dotenv import load_dotenv

# Загрузка .env
load_dotenv()

DB_PATH = os.getenv('DB_PATH', 'travel_log.db')
DEFAULT_CURRENCY = os.getenv('DEFAULT_CURRENCY', 'USD')

# Убедимся, что каталог для бэкапов существует
BACKUP_DIR = Path('backups')
BACKUP_DIR.mkdir(exist_ok=True)