"""Елфите в работилницата (бонус)."""

# Елфите са настройка на работилницата, а не данни от потребителя,
# затова са описани тук, а не в JSON файла.
# (име, специалност); None означава универсален елф – прави всичко.
ELF_ROSTER = [
    ("Звездичка", "Играчка"),
    ("Тропчо", "Играчка"),
    ("Перко", "Книга"),
    ("Захарчо", "Сладкиш"),
    ("Сръчко", None),
]


class Elf:
    """Елф със специалност. Пази списък със задачите си."""

    def __init__(self, name, specialty=None):
        self.name = name
        self.specialty = specialty
        self.__tasks = []    # частен атрибут

    def is_specialist_for(self, gift):
        return gift.category() == self.specialty

    @property
    def is_universal(self):
        return self.specialty is None

    def assign(self, gift):
        self.__tasks.append(gift)

    @property
    def tasks(self):
        return list(self.__tasks)

    @property
    def task_count(self):
        return len(self.__tasks)

    @property
    def total_hours(self):
        # Полиморфизъм: всеки подарък сам знае времето си.
        return round(float(sum(gift.production_time() for gift in self.__tasks)), 1)

    @property
    def specialty_label(self):
        if self.is_universal:
            return "Универсален"
        return self.specialty


def assign_to_elves(gifts):
    """Разпределя подаръците между елфите и връща списъка с елфи.

    Всеки подарък отива при специалист за неговия вид. Ако няма такъв
    (напр. въглен или пъзел) – при универсален елф. От няколко
    възможни елфа се избира този с най-малко часове работа.
    """
    elves = [Elf(name, specialty) for name, specialty in ELF_ROSTER]
    for gift in gifts:
        candidates = [elf for elf in elves if elf.is_specialist_for(gift)]
        if not candidates:
            candidates = [elf for elf in elves if elf.is_universal]
        least_busy = candidates[0]
        for elf in candidates:
            if elf.total_hours < least_busy.total_hours:
                least_busy = elf
        least_busy.assign(gift)
    return elves
