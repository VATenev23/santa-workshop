"""Помощни функции за проверка на данни, които идват от формите.

Данните от HTML формите винаги са текст. Тези функции ги превръщат
в числа и при грешка хвърлят ValueError със съобщение на български.
"""


def to_number(value, error_message):
    """Превръща текст в число (например "12.5" -> 12.5)."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(error_message)
    # Отхвърля и специални стойности като "nan" и "inf".
    if not -1_000_000 < number < 1_000_000:
        raise ValueError(error_message)
    return number


def to_whole_number(value, error_message):
    """Превръща текст в цяло число (например "7" -> 7)."""
    number = to_number(value, error_message)
    if number != int(number):
        raise ValueError(error_message)
    return int(number)


def to_text(value, error_message):
    """Маха интервалите в началото и края; празен текст е грешка."""
    text = str(value).strip()
    if not text:
        raise ValueError(error_message)
    return text
