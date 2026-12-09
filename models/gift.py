"""Подаръците в работилницата.

Gift е абстрактен клас (общ шаблон). От него наследяват конкретните
видове подаръци: Toy, Book, Sweet, Puzzle и Coal.
"""

from abc import ABC, abstractmethod

from models.validators import to_number, to_whole_number, to_text


def format_price(value):
    """Връща цената като текст, например 12.50 €."""
    return f"{value:.2f} €"


class Gift(ABC):
    """Абстрактен подарък – от него не може да се създаде обект.

    Всеки конкретен подарък ТРЯБВА да реализира category(),
    production_time() и weight().
    """

    # Името и надписът на полето, което е специфично за вида подарък.
    # Наследниците ги задават (напр. Toy -> "min_age").
    EXTRA_FIELD = ""
    EXTRA_LABEL = ""

    def __init__(self, gift_id, name, price):
        self.id = gift_id
        self.name = name      # минава през setter-а за name
        self.price = price    # минава през setter-а за price

    # ---------- Енкапсулация: името и цената са частни ----------

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        self.__name = to_text(value, "Името на подаръка не може да е празно.")

    @property
    def price(self):
        return self.__price

    @price.setter
    def price(self, value):
        value = to_number(value, "Цената трябва да е число.")
        if not 0 <= value <= 10000:
            raise ValueError("Цената трябва да е между 0 и 10000 €.")
        self.__price = round(value, 2)

    @property
    def price_text(self):
        """Цената, готова за показване в шаблона."""
        return format_price(self.price)

    # ---------- Абстракция: всеки вид подарък казва сам ----------

    @abstractmethod
    def category(self):
        """Връща вида на подаръка като текст."""

    @abstractmethod
    def production_time(self):
        """Колко часа е нужно на елфите да го изработят."""

    @abstractmethod
    def weight(self):
        """Колко килограма тежи подаръкът (за шейната)."""

    # ---------- Общи методи (наследниците могат да ги предефинират) ----------

    def is_suitable_for(self, age):
        """Подходящ ли е подаръкът за дете на тази възраст.

        По подразбиране – да. Toy го предефинира (полиморфизъм).
        """
        return True

    def details(self):
        """Кратък текст за специфичното поле (напр. "120 стр.")."""
        return ""

    def describe(self):
        return f"{self.name} ({self.category()}) – {self.production_time()} ч."

    def to_dict(self):
        """Превръща подаръка в речник, за да се запише в JSON."""
        return {
            "category": self.category(),
            "id": self.id,
            "name": self.name,
            "price": self.price,
        }

    # ---------- Специални методи ----------

    def __str__(self):
        return self.describe()

    def __lt__(self, other):
        """Сравнява подаръците по цена – така sorted() ги подрежда."""
        return self.price < other.price


class Toy(Gift):
    """Играчка – има минимална възраст."""

    EXTRA_FIELD = "min_age"
    EXTRA_LABEL = "Минимална възраст (години)"

    def __init__(self, gift_id, name, price, min_age):
        super().__init__(gift_id, name, price)
        self.min_age = min_age

    @property
    def min_age(self):
        return self._min_age

    @min_age.setter
    def min_age(self, value):
        message = "Минималната възраст трябва да е цяло число между 0 и 14."
        value = to_whole_number(value, message)
        if not 0 <= value <= 14:
            raise ValueError(message)
        self._min_age = value

    def category(self):
        return "Играчка"

    def production_time(self):
        return 3

    def weight(self):
        return 1.0

    def is_suitable_for(self, age):
        return age >= self.min_age

    def details(self):
        return f"от {self.min_age} г."

    def to_dict(self):
        data = super().to_dict()      # общите полета от Gift
        data["min_age"] = self.min_age
        return data


class Book(Gift):
    """Книга – времето за изработка зависи от страниците."""

    EXTRA_FIELD = "pages"
    EXTRA_LABEL = "Брой страници"

    def __init__(self, gift_id, name, price, pages):
        super().__init__(gift_id, name, price)
        self.pages = pages

    @property
    def pages(self):
        return self._pages

    @pages.setter
    def pages(self, value):
        message = "Броят страници трябва да е цяло число между 1 и 5000."
        value = to_whole_number(value, message)
        if not 1 <= value <= 5000:
            raise ValueError(message)
        self._pages = value

    def category(self):
        return "Книга"

    def production_time(self):
        return 1 + self.pages // 100

    def weight(self):
        return round(self.pages / 400, 2)

    def details(self):
        return f"{self.pages} стр."

    def to_dict(self):
        data = super().to_dict()
        data["pages"] = self.pages
        return data


class Sweet(Gift):
    """Сладкиш – има тегло в грамове."""

    EXTRA_FIELD = "weight_g"
    EXTRA_LABEL = "Тегло (грамове)"

    def __init__(self, gift_id, name, price, weight_g):
        super().__init__(gift_id, name, price)
        self.weight_g = weight_g

    @property
    def weight_g(self):
        return self._weight_g

    @weight_g.setter
    def weight_g(self, value):
        message = "Теглото трябва да е число между 1 и 20000 г."
        value = to_number(value, message)
        if not 1 <= value <= 20000:
            raise ValueError(message)
        self._weight_g = value

    def category(self):
        return "Сладкиш"

    def production_time(self):
        return 0.5

    def weight(self):
        return round(self.weight_g / 1000, 2)

    def details(self):
        return f"{self.weight_g:g} г."

    def to_dict(self):
        data = super().to_dict()
        data["weight_g"] = self.weight_g
        return data


class Puzzle(Gift):
    """Пъзел – нов вид подарък (бонус).

    Добавен е само в този файл и в речника GIFT_TYPES.
    Workshop не е променян – отчетът работи благодарение на полиморфизма.
    """

    EXTRA_FIELD = "pieces"
    EXTRA_LABEL = "Брой части"

    def __init__(self, gift_id, name, price, pieces):
        super().__init__(gift_id, name, price)
        self.pieces = pieces

    @property
    def pieces(self):
        return self._pieces

    @pieces.setter
    def pieces(self, value):
        message = "Пъзелът трябва да има цяло число между 10 и 5000 части."
        value = to_whole_number(value, message)
        if not 10 <= value <= 5000:
            raise ValueError(message)
        self._pieces = value

    def category(self):
        return "Пъзел"

    def production_time(self):
        return 1 + self.pieces // 500

    def weight(self):
        return round(0.2 + self.pieces / 1000, 2)

    def details(self):
        return f"{self.pieces} части"

    def to_dict(self):
        data = super().to_dict()
        data["pieces"] = self.pieces
        return data


class Coal(Gift):
    """Въглен – за лошите деца. Не е в каталога и не се записва."""

    def __init__(self):
        super().__init__(0, "Въглен", 0)

    def category(self):
        return "Въглен"

    def production_time(self):
        return 0.1

    def weight(self):
        return 0.5


# Речник: вид подарък -> клас. Използва се при добавяне от формата
# и при зареждане от JSON. Нов вид подарък = нов клас + един ред тук.
GIFT_TYPES = {
    "Играчка": Toy,
    "Книга": Book,
    "Сладкиш": Sweet,
    "Пъзел": Puzzle,
}


def all_categories():
    """Всички видове подаръци, включително въглена (за отчета)."""
    return list(GIFT_TYPES) + [Coal().category()]
