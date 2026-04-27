import logging
import sys

def setup_logger():
    logger = logging.getLogger('TripLog')
    logger.setLevel(logging.INFO)

    # Обработчик для файла
    file_handler = logging.FileHandler('app.log', encoding='utf-8')
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))

    # Обработчик для консоли (опционально)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

# Глобальный логгер (инициализируется при импорте)
logger = setup_logger()