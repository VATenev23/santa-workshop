"""Автоматични тестове на моделите (бонус задача „Тестове“).

Стартиране от папката на проекта:
    python -m unittest -v test_models

Важно: тестовете НИКОГА не пипат data/workshop.json.
Всяка работилница в тестовете получава JsonStorage с път към
временна папка (tempfile.TemporaryDirectory), която се изтрива
автоматично след теста. Това е възможно, защото Workshop получава
обекта за съхранение като параметър (dependency injection).
"""

import os
import tempfile
import unittest
from datetime import date

from models.child import Child
from models.gift import GIFT_TYPES, Book, Coal, Gift, Puzzle, Sweet, Toy
from models.sleigh import Sleigh
from models.storage import JsonStorage
from models.workshop import Workshop


def make_temp_workshop(test_case):
    """Създава работилница, която пише във временна папка.

    Връща (workshop, път_до_файла). Временната папка се изтрива сама
    след края на теста (addCleanup).
    """
    temp_dir = tempfile.TemporaryDirectory()
    test_case.addCleanup(temp_dir.cleanup)
    # Подпапката "data" нарочно още НЕ съществува.
    path = os.path.join(temp_dir.name, "data", "workshop.json")
    return Workshop(JsonStorage(path)), path


# ======================================================================
#  Подаръци: абстракция, наследяване, полиморфизъм, валидация
# ======================================================================

class TestGifts(unittest.TestCase):
    """Проверки на класа Gift и наследниците му."""

    def test_gift_is_abstract(self):
        # Абстракция: от абстрактен клас не може да се създаде обект.
        with self.assertRaises(TypeError):
            Gift(1, "Нещо", 5)

    def test_each_subclass_has_own_category(self):
        # Полиморфизъм: едно и също извикване, различен отговор.
        self.assertEqual(Toy(1, "Влакче", 20, 3).category(), "Играчка")
        self.assertEqual(Book(2, "Приказки", 10, 120).category(), "Книга")
        self.assertEqual(Sweet(3, "Шоколад", 5, 250).category(), "Сладкиш")
        self.assertEqual(Puzzle(4, "Замък", 30, 1000).category(), "Пъзел")
        self.assertEqual(Coal().category(), "Въглен")

    def test_production_time_per_type(self):
        # Всеки клас има собствено правило за времето (в часове).
        self.assertEqual(Toy(1, "Влакче", 20, 3).production_time(), 3)
        self.assertEqual(Book(2, "Приказки", 10, 250).production_time(), 3)  # 1 + 250 // 100
        self.assertEqual(Book(3, "Тънка", 10, 99).production_time(), 1)      # 1 + 99 // 100
        self.assertEqual(Sweet(4, "Шоколад", 5, 250).production_time(), 0.5)
        self.assertEqual(Puzzle(5, "Замък", 30, 1000).production_time(), 3)  # 1 + 1000 // 500
        self.assertEqual(Coal().production_time(), 0.1)

    def test_weight_per_type(self):
        # Бонус „Шейна“: всеки вид подарък сам изчислява теглото си (кг).
        self.assertEqual(Toy(1, "Влакче", 20, 3).weight(), 1.0)
        self.assertEqual(Book(2, "Енциклопедия", 10, 400).weight(), 1.0)   # 400 / 400
        self.assertEqual(Sweet(3, "Шоколад", 5, 250).weight(), 0.25)       # 250 / 1000
        self.assertEqual(Puzzle(4, "Замък", 30, 1000).weight(), 1.2)       # 0.2 + 1000 / 1000
        self.assertEqual(Coal().weight(), 0.5)

    def test_coal_is_free(self):
        coal = Coal()
        self.assertEqual(coal.price, 0)
        self.assertEqual(coal.name, "Въглен")

    def test_describe_and_str(self):
        toy = Toy(1, "Влакче", 20, 3)
        self.assertEqual(toy.describe(), "Влакче (Играчка) – 3 ч.")
        self.assertEqual(str(toy), toy.describe())   # __str__ вика describe()

    def test_price_is_rounded_and_text_has_two_decimals(self):
        book = Book(1, "Приказки", "12.5", 120)       # текст от формата
        self.assertEqual(book.price, 12.5)
        self.assertEqual(book.price_text, "12.50 €")

    def test_invalid_price_raises_value_error(self):
        # Енкапсулация: setter-ът на цената не пуска грешни стойности.
        for bad_price in [-1, 10001, "abc", "", "nan", "inf"]:
            with self.subTest(price=bad_price):
                with self.assertRaises(ValueError):
                    Toy(1, "Влакче", bad_price, 3)

    def test_empty_gift_name_raises_value_error(self):
        for bad_name in ["", "   "]:
            with self.subTest(name=bad_name):
                with self.assertRaises(ValueError):
                    Toy(1, bad_name, 10, 3)

    def test_invalid_type_specific_fields_raise_value_error(self):
        # Всяко специфично поле също има setter с валидация.
        with self.assertRaises(ValueError):
            Book(1, "Книга", 10, 0)            # 0 страници
        with self.assertRaises(ValueError):
            Book(1, "Книга", 10, "abc")
        with self.assertRaises(ValueError):
            Book(1, "Книга", 10, 12.5)         # страниците са цяло число
        with self.assertRaises(ValueError):
            Sweet(1, "Бонбони", 5, 0)          # 0 грама
        with self.assertRaises(ValueError):
            Sweet(1, "Бонбони", 5, "nan")
        with self.assertRaises(ValueError):
            Toy(1, "Кубчета", 5, 15)           # минимална възраст над 14
        with self.assertRaises(ValueError):
            Toy(1, "Кубчета", 5, -1)
        with self.assertRaises(ValueError):
            Puzzle(1, "Мини", 5, 5)            # твърде малко части

    def test_private_price_not_reachable_from_outside(self):
        # Името __price се „скрива“ от Python (name mangling).
        toy = Toy(1, "Влакче", 20, 3)
        with self.assertRaises(AttributeError):
            toy.__price

    def test_toy_is_suitable_only_from_min_age(self):
        toy = Toy(1, "Конструктор", 30, 8)
        self.assertFalse(toy.is_suitable_for(7))
        self.assertTrue(toy.is_suitable_for(8))
        # Другите подаръци са подходящи за всички (метод по подразбиране).
        self.assertTrue(Book(2, "Приказки", 10, 120).is_suitable_for(1))

    def test_sorted_orders_gifts_by_price(self):
        # Бонус „Сортиране“: sorted() използва Gift.__lt__.
        cheap = Sweet(1, "Бонбони", 2, 100)
        middle = Book(2, "Приказки", 10, 120)
        expensive = Toy(3, "Влакче", 50, 3)
        self.assertTrue(cheap < expensive)
        self.assertEqual(sorted([expensive, cheap, middle]), [cheap, middle, expensive])

    def test_gift_types_keys_match_category(self):
        # Ключът в речника GIFT_TYPES трябва да е точно category() на класа,
        # иначе зареждането от JSON ще създаде грешен клас.
        samples = [Toy(1, "а", 1, 3), Book(2, "б", 1, 100),
                   Sweet(3, "в", 1, 100), Puzzle(4, "г", 1, 100)]
        self.assertEqual(len(samples), len(GIFT_TYPES))
        for gift in samples:
            self.assertIs(GIFT_TYPES[gift.category()], type(gift))


# ======================================================================
#  Дете: енкапсулация, поведение, желания
# ======================================================================

class TestChild(unittest.TestCase):
    """Проверки на класа Child."""

    def setUp(self):
        # setUp се изпълнява преди ВСЕКИ тест – всеки тест започва „на чисто“.
        self.child = Child(1, "Ани", 8, "София")
        self.toy = Toy(1, "Влакче", 20, 3)
        self.book = Book(2, "Приказки", 10, 120)
        self.sweet = Sweet(3, "Шоколад", 5, 250)

    def test_invalid_age_raises_value_error(self):
        for bad_age in [0, 15, -3, "abc", "", "nan", 7.5]:
            with self.subTest(age=bad_age):
                with self.assertRaises(ValueError):
                    Child(1, "Ани", bad_age, "София")

    def test_age_from_form_text_is_accepted(self):
        self.assertEqual(Child(1, "Ани", "14", "София").age, 14)
        self.assertEqual(Child(1, "Ани", 1, "София").age, 1)

    def test_empty_name_raises_value_error(self):
        for bad_name in ["", "   "]:
            with self.subTest(name=bad_name):
                with self.assertRaises(ValueError):
                    Child(1, bad_name, 8, "София")

    def test_private_attributes_not_reachable(self):
        # __behavior и __wishes са частни – отвън не се виждат с това име.
        with self.assertRaises(AttributeError):
            self.child.__behavior
        with self.assertRaises(AttributeError):
            self.child.__wishes

    def test_behavior_is_read_only(self):
        # behavior има само getter – няма setter, значи не може да се присвоява.
        with self.assertRaises(AttributeError):
            self.child.behavior = 100

    def test_good_and_bad_deeds_change_behavior(self):
        self.child.add_good_deed()
        self.child.add_good_deed()
        self.child.add_bad_deed()
        self.assertEqual(self.child.behavior, 1)

    def test_zero_is_nice_minus_one_is_naughty(self):
        self.assertEqual(self.child.behavior, 0)
        self.assertTrue(self.child.is_nice)        # 0 точки = добро дете
        self.child.add_bad_deed()
        self.assertFalse(self.child.is_nice)       # -1 точка = лошо дете

    def test_wishes_returns_a_copy(self):
        self.child.add_wish(self.toy)
        copy = self.child.wishes
        copy.append(self.book)                     # променяме копието...
        copy.clear()
        self.assertEqual(self.child.wishes, [self.toy])   # ...оригиналът е същият

    def test_max_three_wishes(self):
        self.child.add_wish(self.toy)
        self.child.add_wish(self.book)
        self.child.add_wish(self.sweet)
        self.assertEqual(self.child.wishes_left, 0)
        with self.assertRaises(ValueError):
            self.child.add_wish(Puzzle(4, "Замък", 30, 1000))
        self.assertEqual(len(self.child.wishes), 3)

    def test_same_gift_cannot_be_wished_twice(self):
        self.child.add_wish(self.toy)
        with self.assertRaises(ValueError):
            self.child.add_wish(self.toy)
        self.assertEqual(self.child.wishes, [self.toy])

    def test_toy_for_older_children_is_rejected(self):
        young = Child(2, "Боби", 5, "Варна")
        big_toy = Toy(9, "Дрон", 80, 10)
        with self.assertRaises(ValueError):
            young.add_wish(big_toy)
        self.assertEqual(young.wishes, [])


# ======================================================================
#  Работилница: писмо, отчет, каталог, обратно броене
# ======================================================================

class TestWorkshop(unittest.TestCase):
    """Проверки на класа Workshop (с временен файл)."""

    def setUp(self):
        self.workshop, self.path = make_temp_workshop(self)
        self.toy = self.workshop.add_gift(
            {"category": "Играчка", "name": "Влакче", "price": "20", "min_age": "3"})
        self.book = self.workshop.add_gift(
            {"category": "Книга", "name": "Приказки", "price": "15.50", "pages": "250"})
        self.big_toy = self.workshop.add_gift(
            {"category": "Играчка", "name": "Дрон", "price": "80", "min_age": "12"})
        self.ani = self.workshop.add_child("Ани", "8", "София")

    def test_add_gift_from_form_creates_right_class(self):
        self.assertIsInstance(self.book, Book)
        self.assertEqual(self.book.pages, 250)
        self.assertEqual(self.book.price, 15.5)

    def test_add_gift_unknown_category_raises(self):
        with self.assertRaises(ValueError):
            self.workshop.add_gift({"category": "Кола", "name": "Х", "price": "1"})

    def test_ids_are_max_plus_one(self):
        self.assertEqual([g.id for g in self.workshop.gifts], [1, 2, 3])
        boby = self.workshop.add_child("Боби", 10, "Варна")
        self.assertEqual(boby.id, 2)

    def test_invalid_child_is_not_added(self):
        with self.assertRaises(ValueError):
            self.workshop.add_child("Ема", "abc", "Русе")
        self.assertEqual(len(self.workshop.children), 1)

    def test_find_child(self):
        self.assertIs(self.workshop.find_child(self.ani.id), self.ani)
        self.assertIsNone(self.workshop.find_child(999))

    def test_record_deed(self):
        self.workshop.record_deed(self.ani, "bad")
        self.assertEqual(self.ani.behavior, -1)
        with self.assertRaises(ValueError):
            self.workshop.record_deed(self.ani, "strange")

    def test_write_letter_adds_gifts(self):
        # Id-тата идват от формата като текст.
        self.workshop.write_letter(self.ani, [str(self.toy.id), str(self.book.id)])
        self.assertEqual(self.ani.wishes, [self.toy, self.book])

    def test_write_letter_is_all_or_nothing(self):
        # Влакчето е наред, но Дронът е за 12+ -> не се добавя НИЩО.
        with self.assertRaises(ValueError):
            self.workshop.write_letter(self.ani, [self.toy.id, self.big_toy.id])
        self.assertEqual(self.ani.wishes, [])

    def test_write_letter_over_limit_adds_nothing(self):
        self.workshop.write_letter(self.ani, [self.toy.id, self.book.id])
        sweet = self.workshop.add_gift(
            {"category": "Сладкиш", "name": "Шоколад", "price": "5", "weight_g": "250"})
        puzzle = self.workshop.add_gift(
            {"category": "Пъзел", "name": "Замък", "price": "30", "pieces": "1000"})
        with self.assertRaises(ValueError):           # 2 + 2 = 4 > 3
            self.workshop.write_letter(self.ani, [sweet.id, puzzle.id])
        self.assertEqual(self.ani.wishes, [self.toy, self.book])

    def test_write_letter_unknown_gift_raises(self):
        with self.assertRaises(ValueError):
            self.workshop.write_letter(self.ani, ["999"])
        with self.assertRaises(ValueError):
            self.workshop.write_letter(self.ani, [])

    def test_clear_letter(self):
        self.workshop.write_letter(self.ani, [self.toy.id])
        self.workshop.clear_letter(self.ani)
        self.assertEqual(self.ani.wishes, [])
        self.assertEqual(self.ani.wishes_left, 3)

    def test_letter_options_disable_unsuitable_gifts(self):
        options = self.workshop.letter_options(self.ani)
        allowed = {option["gift"].name: option["allowed"] for option in options}
        self.assertEqual(allowed, {"Влакче": True, "Приказки": True, "Дрон": False})

    def test_gifts_for_naughty_child_is_coal(self):
        self.workshop.write_letter(self.ani, [self.toy.id])
        self.assertEqual(self.workshop.gifts_for(self.ani), [self.toy])
        self.workshop.record_deed(self.ani, "bad")
        gifts = self.workshop.gifts_for(self.ani)
        self.assertEqual(len(gifts), 1)
        self.assertIsInstance(gifts[0], Coal)

    def test_report_totals(self):
        # Ани (добра): Влакче 20 € / 3 ч. + Приказки 15.50 € / 3 ч.
        # Боби (лош): въглен 0 € / 0.1 ч.
        # Очаквано: 3 подаръка, 6.1 ч., 35.50 €
        self.workshop.write_letter(self.ani, [self.toy.id, self.book.id])
        boby = self.workshop.add_child("Боби", 10, "Варна")
        self.workshop.record_deed(boby, "bad")

        report = self.workshop.report()
        self.assertEqual(report["nice"], [self.ani])
        self.assertEqual(report["naughty"], [boby])
        self.assertEqual(report["gift_count"], 3)
        self.assertEqual(report["total_hours"], 6.1)
        self.assertEqual(report["total_price_text"], "35.50 €")

    def test_report_by_category_includes_zeros_and_coal(self):
        self.workshop.write_letter(self.ani, [self.toy.id])
        boby = self.workshop.add_child("Боби", 10, "Варна")
        self.workshop.record_deed(boby, "bad")
        by_category = dict(self.workshop.report()["by_category"])
        self.assertEqual(by_category, {"Играчка": 1, "Книга": 0, "Сладкиш": 0,
                                       "Пъзел": 0, "Въглен": 1})

    def test_report_hours_are_rounded_in_model(self):
        # 0.1 + 0.1 + 0.1 в Python е 0.30000000000000004 – моделът закръгля.
        self.workshop.record_deed(self.ani, "bad")
        for name in ["Боби", "Вики"]:
            child = self.workshop.add_child(name, 9, "Русе")
            self.workshop.record_deed(child, "bad")
        self.assertEqual(self.workshop.report()["total_hours"], 0.3)

    def test_catalog_filter_and_sort_by_price(self):
        catalog = self.workshop.catalog()
        prices = [gift.price for gift in catalog["gifts"]]
        self.assertEqual(prices, [15.5, 20, 80])          # подредени по цена
        self.assertIsNone(catalog["selected"])

        toys = self.workshop.catalog("Играчка")
        self.assertEqual(toys["gifts"], [self.toy, self.big_toy])
        self.assertEqual(toys["selected"], "Играчка")
        self.assertNotIn("Въглен", toys["categories"])    # въгленът не е в каталога

    def test_countdown_fixed_dates(self):
        cases = [
            (date(2026, 12, 9), 16),
            (date(2026, 12, 24), 1),
            (date(2026, 12, 25), 0),
            (date(2026, 12, 26), 364),    # следващата Коледа е през 2027 г.
            (date(2027, 1, 1), 358),
        ]
        for today, expected_days in cases:
            with self.subTest(today=today):
                self.assertEqual(self.workshop.countdown(today)["days"], expected_days)

    def test_countdown_text(self):
        self.assertIn("16 дни", self.workshop.countdown(date(2026, 12, 9))["text"])
        # 1 ден – единствено число, а не „1 дни“.
        one_day = self.workshop.countdown(date(2026, 12, 24))["text"]
        self.assertIn("1 ден", one_day)
        self.assertNotIn("дни", one_day)
        self.assertIn("Весела Коледа", self.workshop.countdown(date(2026, 12, 25))["text"])


# ======================================================================
#  Съхранение в JSON
# ======================================================================

class TestStorage(unittest.TestCase):
    """Проверки на JsonStorage – запис и зареждане."""

    def test_missing_file_gives_empty_lists(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        storage = JsonStorage(os.path.join(temp_dir.name, "няма_го.json"))
        self.assertEqual(storage.load(), ([], []))

    def test_save_creates_missing_data_folder(self):
        workshop, path = make_temp_workshop(self)
        self.assertFalse(os.path.exists(os.path.dirname(path)))
        workshop.add_child("Ани", 8, "София")       # всяка промяна записва
        self.assertTrue(os.path.exists(path))

    def test_cyrillic_is_saved_readable(self):
        # ensure_ascii=False -> във файла е „Ани“, а не Ани
        workshop, path = make_temp_workshop(self)
        workshop.add_child("Ани", 8, "Стара Загора")
        with open(path, encoding="utf-8") as file:
            text = file.read()
        self.assertIn("Стара Загора", text)

    def test_save_and_load_round_trip(self):
        workshop, path = make_temp_workshop(self)
        toy = workshop.add_gift({"category": "Играчка", "name": "Влакче",
                                 "price": "20", "min_age": "3"})
        book = workshop.add_gift({"category": "Книга", "name": "Приказки",
                                  "price": "15.50", "pages": "250"})
        sweet = workshop.add_gift({"category": "Сладкиш", "name": "Шоколад",
                                   "price": "5", "weight_g": "250"})
        puzzle = workshop.add_gift({"category": "Пъзел", "name": "Замък",
                                    "price": "30", "pieces": "1000"})
        ani = workshop.add_child("Ани", 8, "София")
        workshop.write_letter(ani, [toy.id, book.id, puzzle.id])
        boby = workshop.add_child("Боби", 10, "Варна")
        workshop.record_deed(boby, "bad")
        workshop.record_deed(boby, "bad")

        # Нова работилница чете СЪЩИЯ файл – като рестарт на сървъра.
        loaded = Workshop(JsonStorage(path))

        self.assertEqual([type(g) for g in loaded.gifts], [Toy, Book, Sweet, Puzzle])
        self.assertEqual([g.to_dict() for g in loaded.gifts],
                         [g.to_dict() for g in [toy, book, sweet, puzzle]])
        loaded_ani = loaded.find_child(ani.id)
        loaded_boby = loaded.find_child(boby.id)
        self.assertEqual(loaded_ani.name, "Ани")
        self.assertEqual(loaded_ani.city, "София")
        self.assertEqual([g.name for g in loaded_ani.wishes],
                         ["Влакче", "Приказки", "Замък"])
        # Желанията са свързани с обектите от каталога, а не с копия.
        self.assertIs(loaded_ani.wishes[0], loaded.gifts[0])
        self.assertEqual(loaded_boby.behavior, -2)
        self.assertFalse(loaded_boby.is_nice)


# ======================================================================
#  Бонус задачи: Пъзел, Шейна, Елфи, Маршрут
# ======================================================================

class TestBonus(unittest.TestCase):
    """Проверки на бонус задачите."""

    def setUp(self):
        self.workshop, self.path = make_temp_workshop(self)

    def add(self, category, name, price, field, value):
        """Кратък помощник за добавяне на подарък в работилницата."""
        return self.workshop.add_gift({"category": category, "name": name,
                                       "price": price, field: value})

    def test_puzzle_works_in_report_without_special_code(self):
        puzzle = self.add("Пъзел", "Замък", "30", "pieces", "1000")
        child = self.workshop.add_child("Ани", 8, "София")
        self.workshop.write_letter(child, [puzzle.id])
        report = self.workshop.report()
        self.assertEqual(dict(report["by_category"])["Пъзел"], 1)
        self.assertEqual(report["total_hours"], 3)       # 1 + 1000 // 500
        self.assertEqual(report["total_price_text"], "30.00 €")

    def test_sleigh_refuses_gift_over_capacity(self):
        sleigh = Sleigh(2)
        sleigh.load(Toy(1, "Влакче", 20, 3))       # 1 кг
        sleigh.load(Toy(2, "Кукла", 20, 3))        # 1 кг – точно пълна
        with self.assertRaises(ValueError):
            sleigh.load(Coal())                    # 0.5 кг – вече няма място
        self.assertEqual(len(sleigh), 2)
        self.assertEqual(sleigh.free_kg, 0)

    def test_sleigh_capacity_validation(self):
        for bad_capacity in [0, -5, "abc", "nan"]:
            with self.subTest(capacity=bad_capacity):
                with self.assertRaises(ValueError):
                    Sleigh(bad_capacity)

    def test_elves_specialists_and_universal(self):
        toy = self.add("Играчка", "Влакче", "20", "min_age", "3")
        book = self.add("Книга", "Приказки", "10", "pages", "120")
        sweet = self.add("Сладкиш", "Шоколад", "5", "weight_g", "250")
        puzzle = self.add("Пъзел", "Замък", "30", "pieces", "1000")
        ani = self.workshop.add_child("Ани", 8, "София")
        self.workshop.write_letter(ani, [toy.id, book.id, sweet.id])
        boby = self.workshop.add_child("Боби", 9, "Варна")
        self.workshop.write_letter(boby, [puzzle.id])
        vicky = self.workshop.add_child("Вики", 9, "Русе")
        self.workshop.record_deed(vicky, "bad")               # получава въглен

        report = self.workshop.report()
        for elf in report["elves"]:
            for gift in elf.tasks:
                if elf.is_universal:
                    # Пъзел и въглен нямат специалист -> универсалният елф.
                    self.assertIn(gift.category(), ["Пъзел", "Въглен"])
                else:
                    self.assertEqual(gift.category(), elf.specialty)
        total_tasks = sum(elf.task_count for elf in report["elves"])
        self.assertEqual(total_tasks, report["gift_count"])   # 5 подаръка

    def test_two_toys_are_shared_between_toy_elves(self):
        toy1 = self.add("Играчка", "Влакче", "20", "min_age", "3")
        toy2 = self.add("Играчка", "Кукла", "25", "min_age", "3")
        child = self.workshop.add_child("Ани", 8, "София")
        self.workshop.write_letter(child, [toy1.id, toy2.id])
        toy_elves = [elf for elf in self.workshop.report()["elves"]
                     if elf.specialty == "Играчка"]
        self.assertEqual([elf.task_count for elf in toy_elves], [1, 1])

    def test_sleigh_route_groups_by_sorted_city(self):
        toy = self.add("Играчка", "Влакче", "20", "min_age", "3")
        for name, city in [("Ани", "София"), ("Боби", "Варна"), ("Вики", "Пловдив"),
                           ("Гого", "Варна")]:
            child = self.workshop.add_child(name, 8, city)
            self.workshop.write_letter(child, [toy.id])
        route = self.workshop.sleigh_route()
        self.assertEqual([c["city"] for c in route["cities"]], ["Варна", "Пловдив", "София"])
        varna = route["cities"][0]
        self.assertEqual([stop["child"].name for stop in varna["children"]], ["Боби", "Гого"])
        self.assertEqual(varna["weight_kg"], 2.0)
        self.assertEqual(route["loaded_kg"], 4.0)
        self.assertEqual(route["left_behind"], [])

    def test_sleigh_route_left_behind_over_15_kg(self):
        # Три сладкиша по 6 кг = 18 кг > 15 кг -> третият остава на земята.
        sweets = [self.add("Сладкиш", f"Торта {n}", "40", "weight_g", "6000")
                  for n in range(1, 4)]
        child = self.workshop.add_child("Ани", 8, "София")
        self.workshop.write_letter(child, [gift.id for gift in sweets])
        route = self.workshop.sleigh_route()
        self.assertEqual(route["capacity_kg"], 15)
        self.assertEqual(route["loaded_count"], 2)
        self.assertEqual(route["loaded_kg"], 12.0)
        self.assertEqual(route["free_kg"], 3.0)
        self.assertEqual(len(route["left_behind"]), 1)
        self.assertEqual(route["left_behind"][0]["child_name"], "Ани")
        self.assertIs(route["left_behind"][0]["gift"], sweets[2])


if __name__ == "__main__":
    unittest.main()
