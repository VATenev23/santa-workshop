"""Записване и зареждане на данните от JSON файл."""

import json
import os

from models.child import Child
from models.gift import GIFT_TYPES


class JsonStorage:
    """Скрива КАК се пазят данните (енкапсулация и абстракция).

    Останалият код вика само load() и save(). Ако някой ден JSON файлът
    се смени с база данни, ще се промени само този клас.
    """

    def __init__(self, path):
        self.__path = path   # частен атрибут – пътят до файла

    def save(self, children, gifts):
        data = {
            "gifts": [gift.to_dict() for gift in gifts],
            "children": [child.to_dict() for child in children],
        }
        folder = os.path.dirname(self.__path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        # Първо пишем във временен файл и после го преименуваме.
        # Така, ако програмата спре по средата, старите данни не се губят.
        temp_path = self.__path + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
        os.replace(temp_path, self.__path)

    def load(self):
        """Връща (деца, подаръци). Ако файлът липсва – два празни списъка."""
        if not os.path.exists(self.__path):
            return [], []
        with open(self.__path, encoding="utf-8") as file:
            data = json.load(file)

        gifts = []
        for item in data.get("gifts", []):
            gift = self.__make_gift(item)
            if gift is not None:
                gifts.append(gift)

        gifts_by_id = {gift.id: gift for gift in gifts}
        children = []
        for item in data.get("children", []):
            child = Child(item["id"], item["name"], item["age"],
                          item["city"], item.get("behavior", 0))
            # Желанията са записани като id-та – свързваме ги отново
            # с обектите от каталога.
            for gift_id in item.get("wishes", []):
                gift = gifts_by_id.get(gift_id)
                if gift is None:
                    continue
                try:
                    child.add_wish(gift)
                except ValueError:
                    pass   # пропускаме желание, което вече не е валидно
            children.append(child)
        return children, gifts

    def __make_gift(self, item):
        """Създава обект от правилния клас според полето "category"."""
        item = dict(item)                   # копие, за да не променяме оригинала
        gift_class = GIFT_TYPES.get(item.pop("category", None))
        if gift_class is None:
            return None
        gift_id = item.pop("id")
        # Останалите ключове (name, price, min_age/pages/...) съвпадат
        # с имената на параметрите на конструктора.
        return gift_class(gift_id, **item)
