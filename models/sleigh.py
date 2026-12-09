"""Шейната на Дядо Коледа (бонус)."""

from models.validators import to_number


class Sleigh:
    """Шейна с максимален товар в килограми.

    Отказва подарък, който не се побира. Теглото се взима с
    gift.weight() – всеки вид подарък го изчислява по свой начин
    (полиморфизъм).
    """

    CAPACITY_KG = 15.0

    def __init__(self, capacity_kg=CAPACITY_KG):
        self.capacity_kg = capacity_kg   # минава през setter-а
        self.__gifts = []                # частен атрибут

    @property
    def capacity_kg(self):
        return self.__capacity_kg

    @capacity_kg.setter
    def capacity_kg(self, value):
        message = "Капацитетът на шейната трябва да е положително число."
        value = to_number(value, message)
        if value <= 0:
            raise ValueError(message)
        self.__capacity_kg = value

    @property
    def current_kg(self):
        return round(sum(gift.weight() for gift in self.__gifts), 2)

    @property
    def free_kg(self):
        return round(self.capacity_kg - self.current_kg, 2)

    @property
    def gifts(self):
        return list(self.__gifts)

    def load(self, gift):
        """Товари подарък или хвърля ValueError, ако не се побира."""
        if gift.weight() > self.free_kg:
            raise ValueError(f"„{gift.name}“ не се побира в шейната.")
        self.__gifts.append(gift)

    def __len__(self):
        """len(sleigh) връща броя на натоварените подаръци."""
        return len(self.__gifts)
