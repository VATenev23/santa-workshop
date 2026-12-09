"""Моделът на приложението.

Тук се създава единственият обект workshop, който контролерите използват.
Пътят до JSON файла се строи спрямо този файл, а не спрямо папката,
от която е стартиран сървърът.
"""

import os

from models.storage import JsonStorage
from models.workshop import Workshop

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(PROJECT_DIR, "data", "workshop.json")

workshop = Workshop(JsonStorage(DATA_FILE))
