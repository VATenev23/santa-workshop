"""Работилницата – цялата логика на приложението е тук."""

from datetime import date

from models.child import Child
from models.elf import assign_to_elves
from models.gift import GIFT_TYPES, Coal, all_categories, format_price
from models.sleigh import Sleigh
from models.validators import to_whole_number


class Workshop:
    """Абстракция: контролерите викат например workshop.report(),
    без да знаят как точно се изчислява отчетът или как се пазят данните.

    Workshop никога не проверява конкретния клас на подаръка
    (няма if type(gift) == Toy). Вместо това вика общите методи
    category(), production_time(), weight() и is_suitable_for().
    """

    def __init__(self, storage):
        self.__storage = storage     # частен атрибут – обект JsonStorage
        self.children, self.gifts = storage.load()

    def _save(self):
        """Записва всичко след всяка промяна."""
        self.__storage.save(self.children, self.gifts)

    # ---------- Търсене ----------

    def find_child(self, child_id):
        for child in self.children:
            if child.id == child_id:
                return child
        return None

    def find_gift(self, gift_id):
        for gift in self.gifts:
            if gift.id == gift_id:
                return gift
        return None

    def _next_id(self, items):
        """Следващото свободно id: най-голямото досега + 1."""
        return max((item.id for item in items), default=0) + 1

    # ---------- Деца ----------

    def add_child(self, name, age, city):
        """Създава дете. Ако данните са грешни, Child хвърля ValueError."""
        child = Child(self._next_id(self.children), name, age, city)
        self.children.append(child)
        self._save()
        return child

    def record_deed(self, child, deed_type):
        """Добро ("good") или лошо ("bad") дело."""
        if deed_type == "good":
            child.add_good_deed()
        elif deed_type == "bad":
            child.add_bad_deed()
        else:
            raise ValueError("Непознат вид дело.")
        self._save()

    # ---------- Подаръци ----------

    def gift_form(self, category=None):
        """Данни за формата „Нов подарък“: всички видове и избрания."""
        options = []
        for name, gift_class in GIFT_TYPES.items():
            options.append({
                "category": name,
                "field": gift_class.EXTRA_FIELD,
                "label": gift_class.EXTRA_LABEL,
            })
        selected = None
        for option in options:
            if option["category"] == category:
                selected = option
        return {"options": options, "selected": selected}

    def add_gift(self, form_data):
        """Създава подарък от вида, избран във формата."""
        gift_class = GIFT_TYPES.get(form_data.get("category"))
        if gift_class is None:
            raise ValueError("Изберете вид подарък.")
        gift = gift_class(self._next_id(self.gifts),
                          form_data.get("name", ""),
                          form_data.get("price", ""),
                          form_data.get(gift_class.EXTRA_FIELD, ""))
        self.gifts.append(gift)
        self._save()
        return gift

    def catalog(self, category=None):
        """Каталогът, по желание филтриран по вид. Подреден по цена."""
        if category:
            gifts = [gift for gift in self.gifts if gift.category() == category]
        else:
            gifts = self.gifts
        return {
            "gifts": sorted(gifts),       # sorted() използва Gift.__lt__
            "categories": list(GIFT_TYPES),
            "selected": category,
        }

    # ---------- Писмо до Дядо Коледа ----------

    def letter_options(self, child):
        """Кои подаръци може да избере детето и защо някои не може."""
        options = []
        wishes = child.wishes
        for gift in sorted(self.gifts):
            if gift in wishes:
                options.append({"gift": gift, "allowed": False,
                                "note": "Вече е в писмото"})
            elif not gift.is_suitable_for(child.age):
                options.append({"gift": gift, "allowed": False,
                                "note": "Не е подходящ за възрастта"})
            else:
                options.append({"gift": gift, "allowed": True, "note": ""})
        return options

    def write_letter(self, child, gift_ids):
        """Добавя избраните подаръци – или всички, или нито един."""
        if not gift_ids:
            raise ValueError("Изберете поне един подарък.")
        gifts = []
        for raw_id in gift_ids:
            gift = self.find_gift(to_whole_number(raw_id, "Невалиден подарък."))
            if gift is None:
                raise ValueError("Подаръкът не е намерен.")
            gifts.append(gift)
        child.add_wishes(gifts)       # проверява всичко преди да добави
        self._save()

    def clear_letter(self, child):
        child.clear_wishes()
        self._save()

    def gifts_for(self, child):
        """Добрите деца получават желанията си, лошите – въглен."""
        if child.is_nice:
            return child.wishes
        return [Coal()]

    # ---------- Начална страница ----------

    def countdown(self, today=None):
        """Колко дни остават до Коледа (25 декември)."""
        if today is None:
            today = date.today()
        christmas = date(today.year, 12, 25)
        if today > christmas:                       # след Коледа –
            christmas = date(today.year + 1, 12, 25)  # следващата година
        days = (christmas - today).days
        if days == 0:
            text = "Весела Коледа!"
            unit = "дни"
        elif days == 1:
            text = "До Коледа остава 1 ден!"
            unit = "ден"
        else:
            text = f"До Коледа остават {days} дни!"
            unit = "дни"
        return {"days": days, "text": text, "unit": unit}

    # ---------- Отчет ----------

    def report(self):
        """Отчетът на работилницата – всичко е изчислено тук,
        шаблонът само го показва."""
        deliveries = []
        all_gifts = []
        for child in self.children:
            gifts = self.gifts_for(child)
            deliveries.append({"child": child, "gifts": gifts})
            all_gifts.extend(gifts)

        # Полиморфизъм: за всеки подарък се вика category() и
        # production_time() – всеки клас отговаря по свой начин.
        counts = {category: 0 for category in all_categories()}
        for gift in all_gifts:
            counts[gift.category()] = counts.get(gift.category(), 0) + 1

        total_hours = sum(gift.production_time() for gift in all_gifts)
        total_price = sum(gift.price for gift in all_gifts)

        return {
            "nice": [child for child in self.children if child.is_nice],
            "naughty": [child for child in self.children if not child.is_nice],
            "deliveries": deliveries,
            "gift_count": len(all_gifts),
            "total_hours": round(total_hours, 1),
            "total_price_text": format_price(total_price),
            "by_category": list(counts.items()),
            "elves": assign_to_elves(all_gifts),
        }

    # ---------- Маршрут на шейната (бонус) ----------

    def sleigh_route(self):
        """Групира децата по град и товари подаръците им в шейната."""
        by_city = {}
        for child in self.children:
            by_city.setdefault(child.city, []).append(child)

        sleigh = Sleigh()
        cities = []
        left_behind = []
        for city in sorted(by_city):
            stops = []
            city_weight = 0
            for child in by_city[city]:
                gifts = self.gifts_for(child)
                stops.append({"child": child, "gifts": gifts})
                for gift in gifts:
                    city_weight += gift.weight()     # полиморфизъм
                    try:
                        sleigh.load(gift)
                    except ValueError:
                        left_behind.append({"child_name": child.name,
                                            "gift": gift})
            cities.append({"city": city, "children": stops,
                           "weight_kg": round(city_weight, 2)})

        return {
            "cities": cities,
            "capacity_kg": sleigh.capacity_kg,
            "loaded_kg": sleigh.current_kg,
            "free_kg": sleigh.free_kg,
            "loaded_count": len(sleigh),
            "left_behind": left_behind,
        }
