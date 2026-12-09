"""Детето, което е написало писмо до Дядо Коледа."""

from models.validators import to_whole_number, to_text


class Child:
    """Дете с точки за поведение и списък с желания.

    Енкапсулация: точките (__behavior) и желанията (__wishes) са частни.
    Променят се само чрез методите на класа, които пазят правилата.
    """

    MAX_WISHES = 3

    def __init__(self, child_id, name, age, city, behavior=0):
        self.id = child_id
        self.name = name             # валидира се от setter-а
        self.age = age               # валидира се от setter-а
        self.city = city             # валидира се от setter-а
        self.__behavior = int(behavior)   # частен атрибут
        self.__wishes = []                # частен атрибут

    # ---------- Свойства със setter-и и валидация ----------

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = to_text(value, "Името не може да е празно.")

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, value):
        message = "Възрастта трябва да е цяло число между 1 и 14 години."
        value = to_whole_number(value, message)
        if not 1 <= value <= 14:
            raise ValueError(message)
        self._age = value

    @property
    def city(self):
        return self._city

    @city.setter
    def city(self, value):
        city = to_text(value, "Градът не може да е празен.")
        # "софия" и "София" трябва да са един и същи град.
        self._city = city[0].upper() + city[1:]

    # ---------- Свойства само за четене (без setter) ----------

    @property
    def behavior(self):
        return self.__behavior

    @property
    def is_nice(self):
        return self.__behavior >= 0

    @property
    def wishes(self):
        return list(self.__wishes)   # връщаме копие, а не оригинала

    @property
    def wishes_left(self):
        return Child.MAX_WISHES - len(self.__wishes)

    # ---------- Поведение ----------

    def add_good_deed(self):
        self.__behavior += 1

    def add_bad_deed(self):
        self.__behavior -= 1

    # ---------- Желания ----------

    def add_wishes(self, gifts):
        """Добавя няколко желания наведнъж – или всички, или нито едно.

        Първо се проверяват ВСИЧКИ подаръци и чак след това се добавят.
        Така при грешка писмото не остава наполовина записано.
        """
        if len(self.__wishes) + len(gifts) > Child.MAX_WISHES:
            raise ValueError(f"Не може повече от {Child.MAX_WISHES} желания!")
        chosen_ids = []
        for gift in gifts:
            if gift in self.__wishes:
                raise ValueError(f"„{gift.name}“ вече е в писмото.")
            if gift.id in chosen_ids:
                raise ValueError(f"„{gift.name}“ е избран два пъти.")
            # Полиморфизъм: всеки вид подарък сам решава дали е подходящ.
            if not gift.is_suitable_for(self.age):
                raise ValueError(
                    f"„{gift.name}“ не е подходящ за дете на {self.age} г.")
            chosen_ids.append(gift.id)
        self.__wishes.extend(gifts)

    def add_wish(self, gift):
        """Добавя едно желание (със същите проверки)."""
        self.add_wishes([gift])

    def clear_wishes(self):
        self.__wishes.clear()

    # ---------- Запис и текст ----------

    def to_dict(self):
        """Желанията се записват само като id-та на подаръците."""
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "city": self.city,
            "behavior": self.behavior,
            "wishes": [gift.id for gift in self.__wishes],
        }

    def __str__(self):
        return f"{self.name}, {self.age} г., {self.city}"
