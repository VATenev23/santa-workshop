"""Създава примерни данни в data/workshop.json за демонстрация.

Стартиране:  python seed.py
ВНИМАНИЕ: изтрива текущите данни и ги заменя с примерните.

Данните се създават през методите на Workshop, така че минават
през същата валидация като данните от формите.
"""

import os

from models import DATA_FILE
from models.storage import JsonStorage
from models.workshop import Workshop

GIFTS = [
    {"category": "Играчка", "name": "Дървено влакче", "price": "25", "min_age": "3"},
    {"category": "Играчка", "name": "Дрон с камера", "price": "80", "min_age": "10"},
    {"category": "Играчка", "name": "Плюшено мече", "price": "18", "min_age": "1"},
    {"category": "Книга", "name": "Малкият принц", "price": "12.50", "pages": "120"},
    {"category": "Книга", "name": "Хари Потър", "price": "24", "pages": "350"},
    {"category": "Книга", "name": "Голямата енциклопедия", "price": "45", "pages": "1600"},
    {"category": "Сладкиш", "name": "Шоколад", "price": "4.20", "weight_g": "250"},
    {"category": "Сладкиш", "name": "Кутия меденки", "price": "15", "weight_g": "3000"},
    {"category": "Сладкиш", "name": "Бонбони", "price": "3.50", "weight_g": "300"},
    {"category": "Пъзел", "name": "Карта на света", "price": "30", "pieces": "3000"},
]

# (име, възраст, град, точки за поведение, желания по име)
CHILDREN = [
    ("Мария", 7, "София", 3,
     ["Дървено влакче", "Голямата енциклопедия", "Кутия меденки"]),
    ("Иван", 10, "Пловдив", 1,
     ["Дрон с камера", "Карта на света", "Хари Потър"]),
    ("Петя", 4, "Варна", 2, ["Плюшено мече", "Шоколад"]),
    ("Георги", 9, "София", -2, ["Дървено влакче", "Бонбони"]),
    ("Никол", 12, "Пловдив", 0, []),
    ("Стефан", 8, "Бургас", -1, ["Малкият принц"]),
]


def main():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    workshop = Workshop(JsonStorage(DATA_FILE))

    gift_ids = {}
    for data in GIFTS:
        gift = workshop.add_gift(data)
        gift_ids[gift.name] = gift.id

    for name, age, city, behavior, wishes in CHILDREN:
        child = workshop.add_child(name, age, city)
        for _ in range(abs(behavior)):
            workshop.record_deed(child, "good" if behavior > 0 else "bad")
        if wishes:
            workshop.write_letter(child, [gift_ids[wish] for wish in wishes])

    print(f"Готово: {len(workshop.children)} деца и "
          f"{len(workshop.gifts)} подаръка в {DATA_FILE}")


if __name__ == "__main__":
    main()
