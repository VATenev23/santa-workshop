# 🎄 Работилницата на Дядо Коледа

Уеб приложение на Python и Flask, с което елфите управляват подготовката за Коледа:
каталог с подаръци, деца с добри и лоши дела, писма до Дядо Коледа и отчет за работилницата.

**Автор:** Валери, 11 клас

**Технологии:** Python 3.10+, Flask 3, Jinja2, HTML, CSS, JSON файл за данни.
Без база данни и без външни CSS/JS библиотеки – работи и без интернет.

## Стартиране

```bash
python -m venv venv
venv\Scripts\activate              # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python app.py
```

След това отворете <http://127.0.0.1:5000> в браузъра.

Полезни команди:

| Команда | Какво прави |
|---|---|
| `python seed.py` | Връща примерните данни (6 деца, 10 подаръка) в `data/workshop.json` |
| `python -m unittest -v` | Пуска автоматичните тестове на моделите |

## Какво може приложението

- **Начална страница** – приветствие и обратно броене „До Коледа остават N дни“.
- **Подаръци** – каталог, подреден по цена, с филтър по вид (`/gifts/?category=Книга`)
  и форма за нов подарък (играчка, книга, сладкиш или пъзел).
- **Деца** – списък, добавяне с валидация, страница с детайли, бутони „Добро дело“ и „Лошо дело“.
- **Писмо до Дядо Коледа** – до 3 желания; играчки за по-големи деца не могат да се изберат;
  писмото може да се изчисти.
- **Отчет** – добри и лоши деца, кой какво получава (лошите – въглен), общо време,
  обща стойност, брой подаръци по вид и разпределение между елфите.
- **Маршрут на шейната** – децата, групирани по град, и товарът на шейната.
- Всички данни се записват в `data/workshop.json` след всяка промяна.

## Архитектура MVC

| Слой | Папка | Отговорност |
|---|---|---|
| Model | `models/` | Данните и цялата логика. Не използва Flask и не съдържа HTML. |
| View | `templates/` | Jinja2 шаблони – само показват готови данни (цикли и условия, без изчисления). |
| Controller | `controllers/` | Flask Blueprint-и – приемат заявката, викат един метод на модела, избират шаблон. |

Пример за една заявка – натискане на „Добро дело“:

1. Браузърът изпраща `POST /children/3/deed` с поле `type=good`.
2. `child_controller.deed()` намира детето с `workshop.find_child(3)`.
3. Контролерът вика `workshop.record_deed(child, "good")`.
4. Моделът вика `child.add_good_deed()` и записва JSON файла.
5. Контролерът пренасочва към `/children/3` и шаблонът `children/detail.html` показва новите точки.

## Къде са четирите принципа на ООП

| Принцип | Файл и клас | Какво точно |
|---|---|---|
| **Абстракция** | `models/gift.py` – `Gift(ABC)` | Абстрактен клас с 3 абстрактни метода: `category()`, `production_time()`, `weight()`. `Gift(...)` хвърля `TypeError`. |
| | `models/workshop.py` – `Workshop` | Контролерите викат `workshop.report()`, без да знаят как се изчислява. |
| | `models/storage.py` – `JsonStorage` | Скрива как се пазят данните – смяна с база данни засяга само този клас. |
| **Енкапсулация** | `models/child.py` – `Child` | Частни `__behavior` и `__wishes`; променят се само чрез `add_good_deed()`, `add_bad_deed()`, `add_wishes()`. `wishes` връща копие. |
| | `models/gift.py` – `Gift` | Частни `__name` и `__price` с `@property` и setter с валидация. |
| | setter-и с `ValueError` | `Child.name`, `Child.age`, `Child.city`, `Gift.name`, `Gift.price`, `Toy.min_age`, `Book.pages`, `Sweet.weight_g`, `Puzzle.pieces`, `Sleigh.capacity_kg` |
| | други частни атрибути | `Workshop.__storage`, `JsonStorage.__path`, `Sleigh.__gifts`, `Elf.__tasks` |
| **Наследяване** | `models/gift.py` | `Toy`, `Book`, `Sweet`, `Puzzle`, `Coal` наследяват `Gift`. `super().__init__()` във всеки конструктор, `super().to_dict()` в `to_dict()`. |
| | `templates/` | Всички шаблони наследяват `base.html` (`{% extends %}`). |
| **Полиморфизъм** | `models/workshop.py` – `report()` | За всеки подарък се вика `category()` и `production_time()` – всеки клас отговаря по свой начин. Няма `if type(gift) == ...`. |
| | `models/workshop.py` – `sleigh_route()`, `models/sleigh.py` | `gift.weight()` за всеки вид подарък. |
| | `models/child.py` – `add_wishes()` | `gift.is_suitable_for(age)` – само `Toy` го предефинира. |
| | `models/elf.py` – `Elf.total_hours` | Сума от `production_time()` на различни подаръци. |
| | шаблоните | `gift.describe()` и `gift.details()` без проверка на вида. |
| | специални методи | `Gift.__str__`, `Gift.__lt__` (сортиране по цена със `sorted()`), `Sleigh.__len__`. |

## Бонус задачи

| Бонус | Къде |
|---|---|
| Шейна с максимален товар | `models/sleigh.py` – `Sleigh`; всеки подарък има `weight()` |
| Елфи със специалност | `models/elf.py` – `Elf`, `assign_to_elves()`; секция в отчета |
| Маршрут на шейната по градове | `/route`, `Workshop.sleigh_route()`, `templates/route.html` |
| Сортиране с `__lt__` | `Gift.__lt__`; `Workshop.catalog()` използва `sorted()` |
| Автоматични тестове | `test_models.py` (модул `unittest`) |
| Нов вид подарък | `Puzzle` в `models/gift.py` + един ред в `GIFT_TYPES`. `Workshop` не е променян. |

## Структура

```
app.py                  създава Flask приложението
seed.py                 примерни данни
test_models.py          тестове
models/                 gift.py, child.py, workshop.py, storage.py, sleigh.py, elf.py, validators.py
controllers/            main_controller.py, gift_controller.py, child_controller.py
templates/              base.html, index.html, report.html, route.html, 404.html, gifts/, children/
static/style.css        коледен дизайн
data/workshop.json      данните
```
