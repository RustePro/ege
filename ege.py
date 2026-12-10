# -*- coding: utf-8 -*-
"""Однофайловый тренажёр по типовым заданиям ЕГЭ по информатике."""

import ast
from collections import Counter
from functools import lru_cache
from itertools import permutations, product
from math import inf
import os
from pathlib import Path
import re
import sys
from textwrap import fill


GUIDES = {
    1: ("Граф и таблица дорог",
        "Сначала посчитай степени вершин на схеме и в таблице. Затем проверь, какие пары "
        "соединены. После сопоставления используй веса из таблицы. Для маршрута различай "
        "прямую дорогу, сумму по заданному пути и кратчайший путь."),
    2: ("Таблица истинности",
        "Перебери все наборы переменных и оставь строки с нужным значением F. "
        "Перебери порядок столбцов. Каждой строке фрагмента должна соответствовать "
        "своя строка полной таблицы. Пустые клетки подходят под 0 и под 1."),
    3: ("Связанные таблицы",
        "Найди поля, которыми связаны таблицы (например, код товара и код магазина). "
        "Отфильтруй нужные записи по условию. При расчёте оборота проверь знак операции "
        "и используй количество × цену, если требуется денежная сумма."),
    4: ("Двоичное кодирование",
        "По условию Фано ни одно кодовое слово не является началом другого. "
        "Выпиши заданные коды, затем проверь кандидатов от меньшей длины к большей. "
        "Если выбираешь код одной буквы, оставь достаточно свободных продолжений для остальных."),
    5: ("Автомат и двоичная запись",
        "Для каждого N возьми bin(N)[2:]. Выполняй операции над строкой слева направо. "
        "После всех преобразований вычисли R через int(s, 2). Уточни, что требуется "
        "в ответе: исходное N или результат R."),
    6: ("Исполнитель и координаты",
        "Запиши координаты вершин после каждой команды, учитывая направление и перо. "
        "Замкни контур, если он должен быть замкнут. Перебери целые точки в ограничивающем "
        "прямоугольнике и отдельно обработай точки на границе."),
    7: ("Объём изображения или звука",
        "Без сжатия и заголовков изображение занимает ширина × высота × бит на пиксель. "
        "Звук занимает частота × глубина × число каналов × секунды бит. "
        "Для передачи дели число бит на бит/с. 1 Кбайт = 1024 байта, если условие не уточняет единицы."),
    8: ("Комбинаторика и слова",
        "Учитывай длину, алфавит, повторы и ограничения по позициям. Для номера слова "
        "сгенерируй варианты в порядке букв из условия. Уточни, нумеруются все слова "
        "или только те, которые проходят отбор."),
    9: ("Строки электронной таблицы",
        "Запиши условие как отдельную проверку для одной строки. Для повторов считай "
        "частоты каждого числа, для соседства сначала уточни, по исходному или по "
        "отсортированному порядку. Посчитай подходящие строки или нужную сумму."),
    10: ("Поиск по документу",
         "Открой исходный документ и задай поиск с нужным регистром и границами слов. "
         "Проверь область поиска, формы слова, заголовки и сноски по формулировке задачи."),
    11: ("Память для кодирования",
         "Для алфавита размера A нужно (A − 1).bit_length() бит на символ. Если каждый "
         "идентификатор занимает целое число байт, округли вверх отдельно для каждого "
         "идентификатора, затем умножь на число записей."),
    12: ("Редактор и замены",
         "Переноси команды в точном порядке. Для замены первого вхождения используй "
         "s.replace(старое, новое, 1). Условия ЕСЛИ проверяй на текущей строке, "
         "потому что её могли поменять команды выше."),
    13: ("IP-адреса и маски",
         "В Python используй ipaddress.IPv4Network('адрес/маска', strict=False). "
         "Проверь, нужны ли все адреса, только адреса узлов или адреса с фильтром "
         "по числу единиц в 32-битной записи."),
    14: ("Системы счисления",
         "Вычисли выражение как целое число. Для основания p используй divmod(n, p) "
         "до нулевого частного. Остатки идут от младшей цифры к старшей. Для очень "
         "больших оснований храни цифры как числа."),
    15: ("Логическое условие с параметром",
         "Подставь кандидата A, проверь все нужные случаи x и y. Для каждого кандидата "
         "достаточно одного контрпримера, чтобы его отбросить. Для условия «для всех "
         "целых» обоснуй границы перебора или разберись с критическими точками."),
    16: ("Рекурсивные функции",
         "Выдели базовые значения и перепиши рекуррентные формулы дословно. "
         "Если аргументы уменьшаются на каждом вызове, часто удобно заполнить "
         "таблицу от базы вверх. Для дробей избегай округления, если требуются точные числа."),
    17: ("Числа из файла",
         "Прочитай последовательность. Если порог вычисляется по всему файлу, "
         "сначала найди порог. Затем проверь соседние пары или тройки через zip "
         "по сдвинутым срезам. Храни число совпадений и нужный экстремум отдельно."),
    18: ("Динамика по клеткам",
         "Иди по клеткам в порядке разрешённых перемещений. Для каждой клетки "
         "добавь её значение к лучшему из доступных предшественников. Минимум и "
         "максимум веди отдельно. Непроходимые клетки исключи."),
    19: ("Игра: ближайший выигрыш",
         "Отмечай позиции, из которых можно выиграть за один ход. Для условия "
         "«после неудачного хода» ищи хотя бы один ход соперника в такую позицию. "
         "Для условия «при любом ходе» должны подходить все ходы соперника."),
    20: ("Игра: выигрыш вторым ходом",
         "На ходе игрока с искомой стратегией достаточно одного успешного хода. "
         "На ходе соперника проверь все варианты. Если условие исключает выигрыш "
         "первым ходом, отдельно проверь и исключи такие позиции."),
    21: ("Игра: гарантированный выигрыш",
         "Сравни наборы стартовых позиций для двух сроков. Например, если можно "
         "обеспечить выигрыш первым или вторым ходом, но нельзя первым, найди "
         "разность наборов для сроков «до второго» и «до первого» хода игрока."),
    22: ("Процессы и зависимости",
         "Для процесса без предшественников старт равен 0. Для остальных старт "
         "равен максимуму времени завершения всех предшественников. Конец = старт + длительность. "
         "Для задачи об одновременной работе сравни интервалы [старт, конец)."),
    23: ("Количество программ исполнителя",
         "Для каждой достижимой позиции суммируй количество способов прийти из допустимых "
         "предыдущих позиций. Обязательные точки разбивают монотонный путь на участки, "
         "результаты по участкам перемножаются. Запрещённые позиции исключи."),
    24: ("Подстроки в файле",
         "Найди точное правило, что считается допустимым фрагментом. Для условий "
         "вида «не более K символов X» двигай правую границу, а левую сдвигай "
         "ровно до восстановления условия. Для шаблонов проверь случаи на концах файла."),
    25: ("Маски и делимость",
         "В маске числа ? означает ровно одну цифру, * — любое количество цифр. "
         "Перебирай кратные делителю в пределах условия. Для задач про делители "
         "перебирай до isqrt(n), учитывая парные делители и исключая повтор для квадрата."),
    26: ("Обработка большого набора данных",
         "Разбери поля и единицы времени. Для простой упаковки и расписаний "
         "часто помогает сортировка, но критерий выбора зависит от задачи. "
         "Проверь равные значения, границы и второй критерий ответа."),
    27: ("Алгоритм для большого файла",
         "Сначала реши маленький файл эталонным алгоритмом или проверь маленький "
         "пример вручную. Затем замени вложенные переборы на подходящую технику "
         "(префиксные суммы, остатки, окно, сортировку или динамику) и сравни результаты."),
}


class BackToMenu(Exception):
    """Return from an input prompt to the main menu."""


def ask(prompt):
    answer = input(prompt + " > ").strip()
    if answer.lower() in {"/menu", "/меню"}:
        raise BackToMenu
    return answer


def integer(prompt, minimum=None, maximum=None):
    while True:
        try:
            value = int(ask(prompt))
            if (minimum is None or value >= minimum) and (maximum is None or value <= maximum):
                return value
        except ValueError:
            pass
        bounds = []
        if minimum is not None:
            bounds.append("от {}".format(minimum))
        if maximum is not None:
            bounds.append("до {}".format(maximum))
        print("Введи целое число " + " ".join(bounds))


def matrix(size):
    print("Столбцы слева направо: " + " ".join(map(str, range(1, size + 1))))
    print("Вводи полные строки либо только клетки справа от диагонали.")
    print("Пустая клетка: точка, дефис или 0. Разделяй клетки пробелами.")
    rows = []
    for i in range(size):
        while True:
            cells = ask("Строка {}".format(i + 1)).split()
            try:
                values = [0 if cell in {".", "-", "–", "—"} else int(cell) for cell in cells]
                if any(value < 0 for value in values):
                    raise ValueError("Длины должны быть положительными.")
                if len(values) == size:
                    if values[i] or values[:i] != [row[i] for row in rows]:
                        raise ValueError("На диагонали должна быть точка, а таблица симметрична.")
                    rows.append(values)
                elif len(values) == size - i - 1:
                    rows.append([row[i] for row in rows] + [0] + values)
                else:
                    raise ValueError("Проверь число клеток в строке.")
                break
            except ValueError as exc:
                print("Ошибка ввода. {}".format(exc))
    return rows


def vertex_pairs(raw, labels, compact=False):
    pairs = []
    for token in raw.upper().replace(",", " ").split():
        pair = token.split("-")
        if len(pair) == 1 and compact and len(token) == 2:
            pair = list(token)
        if len(pair) != 2 or not all(label in labels for label in pair) or pair[0] == pair[1]:
            raise ValueError("Укажи пару разных вершин из списка, например A-B.")
        pairs.append(tuple(pair))
    return pairs


def graph_matches(labels, edges, weights, fixed):
    diagram = {label: set() for label in labels}
    for left, right in edges:
        diagram[left].add(right)
        diagram[right].add(left)
    table = [{j for j, weight in enumerate(row) if weight} for row in weights]
    candidates = {
        label: [i for i, neighbors in enumerate(table)
                if len(neighbors) == len(diagram[label]) and fixed.get(label, i) == i]
        for label in labels
    }
    order = sorted(labels, key=lambda label: (len(candidates[label]), -len(diagram[label])))
    matched = {}
    used = set()

    def search(depth):
        if depth == len(order):
            yield matched.copy()
            return
        label = order[depth]
        for row in candidates[label]:
            if row in used:
                continue
            if any((other in diagram[label]) != (position in table[row])
                   for other, position in matched.items()):
                continue
            matched[label] = row
            used.add(row)
            yield from search(depth + 1)
            used.remove(row)
            del matched[label]

    yield from search(0)


def analyze_graph(labels, edges, weights, fixed, question, vertices):
    shortest = None
    if question == 3:
        size = len(labels)
        shortest = [[0 if i == j else (weight or inf) for j, weight in enumerate(row)]
                    for i, row in enumerate(weights)]
        for via in range(size):
            for i in range(size):
                for j in range(size):
                    shortest[i][j] = min(shortest[i][j], shortest[i][via] + shortest[via][j])

    examples = []
    answers = set()
    count = 0
    for matched in graph_matches(labels, edges, weights, fixed):
        count += 1
        if len(examples) < 5:
            examples.append("  ".join("{}={}".format(label, matched[label] + 1) for label in labels))
        if question == 1:
            answers.add(tuple(matched[label] + 1 for label in vertices))
        elif question == 2:
            lengths = [weights[matched[left]][matched[right]] for left, right in vertices]
            answers.add(sum(lengths) if all(lengths) else "нет прямой дороги")
        elif question == 3:
            distance = shortest[matched[vertices[0]]][matched[vertices[1]]]
            answers.add(distance if distance != inf else "маршрута нет")
        if count == 10000:
            print("Проверены первые 10 000 сопоставлений. Для точного вывода добавь известные соответствия.")
            return
    print("Подходящих сопоставлений — {}".format(count))
    for example in examples:
        print("  " + example)
    if not count:
        print("Проверь рёбра рисунка, таблицу и известные соответствия.")
    elif len(answers) == 1:
        print("Ответ — " + show_answer(next(iter(answers))))
    elif answers:
        variants = [show_answer(answer) for answer in sorted(
            answers, key=lambda answer: (isinstance(answer, str), answer))]
        print("Ответ зависит от сопоставления. Варианты: " + "; ".join(variants[:12]))
        if len(variants) > 12:
            print("Всего разных ответов — {}".format(len(variants)))


def show_answer(answer):
    if isinstance(answer, tuple):
        return " ".join(map(str, answer))
    return str(answer)


def graph():
    labels = ask("Вершины на рисунке через пробел, например A B C D").upper().split()
    if not 2 <= len(labels) <= 12 or len(set(labels)) != len(labels):
        raise ValueError("Введи от 2 до 12 разных обозначений вершин.")
    if any(not label.isalnum() or label.isdigit() for label in labels):
        raise ValueError("Используй обозначения с буквами, например A или A1.")
    edges = vertex_pairs(ask("Рёбра на рисунке, например A-B A-C B-D"), labels, compact=True)
    if len({frozenset(edge) for edge in edges}) != len(edges):
        raise ValueError("Впиши каждое ребро один раз.")
    weights = matrix(len(labels))
    fixed = {}
    for token in ask("Известные соответствия, например A=2, или Enter").upper().split():
        label, separator, row = token.partition("=")
        if not separator or label not in labels or label in fixed or not row.isdecimal():
            raise ValueError("Проверь формат известных соответствий.")
        index = int(row) - 1
        if not 0 <= index < len(labels) or index in fixed.values():
            raise ValueError("Каждое соответствие должно указывать на отдельную строку таблицы.")
        fixed[label] = index
    print("0 — только сопоставить; 1 — номера вершин; 2 — веса рёбер или их сумма; 3 — кратчайший путь.")
    question = integer("Что найти", 0, 3)
    vertices = []
    if question in (1, 3):
        vertices = ask("Вершины в порядке ответа через пробел").upper().split()
        if not vertices or any(label not in labels for label in vertices):
            raise ValueError("Укажи вершины из списка.")
        if question == 3 and len(vertices) != 2:
            raise ValueError("Для кратчайшего пути нужны две вершины.")
    if question == 2:
        vertices = vertex_pairs(ask("Рёбра для ответа, например A-B B-C"), labels, compact=True)
        if not vertices:
            raise ValueError("Укажи хотя бы одно ребро.")
    analyze_graph(labels, edges, weights, fixed, question, vertices)


def graph_demo():
    print("\nРисунок: A-B, B-C, B-D, C-D. Из условия известно C=1.")
    print("    1  2  3  4\n1   .  7  .  4\n2   7  .  6  2\n3   .  6  .  .\n4   4  2  .  .")
    print("Найдём сумму длин дорог A–B и B–C.")
    analyze_graph(
        "ABCD", [("A", "B"), ("B", "C"), ("B", "D"), ("C", "D")],
        [[0, 7, 0, 4], [7, 0, 6, 2], [0, 6, 0, 0], [4, 2, 0, 0]],
        {"C": 0}, 2, [("A", "B"), ("B", "C")],
    )


def truth_table():
    names = ask("Переменные латиницей через пробел, например x y z w").split()
    if not 1 <= len(names) <= 6 or len(set(names)) != len(names):
        raise ValueError("Нужно от 1 до 6 разных переменных.")
    print("Операции Python: not, and, or, ==, !=. Импликация x → y записывается (x <= y).")
    expression = ast.parse(ask("Формула F"), mode="eval")
    allowed = (ast.Expression, ast.Name, ast.Load, ast.Constant, ast.BoolOp, ast.And,
               ast.Or, ast.UnaryOp, ast.Not, ast.Compare, ast.Eq, ast.NotEq, ast.LtE)
    for node in ast.walk(expression):
        if not isinstance(node, allowed):
            raise ValueError("Используй переменные, скобки и операции из подсказки.")
        if isinstance(node, ast.Name) and node.id not in names:
            raise ValueError("Неизвестная переменная: " + node.id)
        if isinstance(node, ast.Constant) and (type(node.value) is not int or node.value not in (0, 1)):
            raise ValueError("В формуле допустимы только числа 0 и 1.")
        if isinstance(node, ast.Compare) and len(node.ops) != 1:
            raise ValueError("Разделяй сравнения скобками.")
    compiled = compile(expression, "<формула>", "eval")
    print("Впиши строки из задания, включая столбец F. Пропуск — точка. Enter завершает ввод.")
    rows = []
    while True:
        raw = ask("Строка {}".format(len(rows) + 1)).replace(" ", "").replace("?", ".")
        if not raw:
            break
        if len(raw) != len(names) + 1 or set(raw) - set("01."):
            print("Проверь длину. Допустимы 0, 1 и точка.")
            continue
        rows.append(raw)
        if len(rows) == 2 ** len(names):
            break
    if not rows:
        raise ValueError("Введи хотя бы одну строку.")
    table = {}
    for values in product((0, 1), repeat=len(names)):
        table[values] = int(bool(eval(compiled, {"__builtins__": {}}, dict(zip(names, values)))))

    correct = []
    for order in permutations(range(len(names))):
        full = [tuple(str(values[i]) for i in order) + (str(result),)
                for values, result in table.items()]
        assigned = {}

        def assign(row_id, seen):
            for index, values in enumerate(full):
                if index in seen or any(a != "." and a != b for a, b in zip(rows[row_id], values)):
                    continue
                seen.add(index)
                if index not in assigned or assign(assigned[index], seen):
                    assigned[index] = row_id
                    return True
            return False

        if all(assign(row_id, set()) for row_id in range(len(rows))):
            correct.append("".join(names[i] for i in order) if all(len(n) == 1 for n in names)
                           else " ".join(names[i] for i in order))
    if correct:
        print("Подходящих порядков — {}. {}".format(len(correct), "; ".join(correct[:15])))
    else:
        print("Подходящих порядков нет. Проверь формулу и таблицу.")


def prefix_codes():
    known = ask("Известные коды через пробел").split()
    if any(len(word) > 100 or set(word) - {"0", "1"} for word in known):
        raise ValueError("В коде возможны только 0 и 1, не более 100 цифр.")
    if any(a.startswith(b) or b.startswith(a) for i, a in enumerate(known) for b in known[:i]):
        raise ValueError("Известные коды нарушают условие Фано.")
    remaining = integer("Сколько букв ещё без кода, включая искомую", 1)
    max_depth = max(map(len, known), default=1)
    full_capacity = 2 ** max_depth
    occupied = sum(2 ** (max_depth - len(word)) for word in known)
    if occupied == full_capacity:
        print("Свободных кодов нет.")
        return

    def shortest(prefix):
        if prefix in known:
            return []
        if not any(word.startswith(prefix) for word in known):
            if (remaining == 1 or len(prefix) > max_depth
                    or occupied + 2 ** (max_depth - len(prefix)) < full_capacity):
                return [prefix]
            return [prefix + "0", prefix + "1"]
        return shortest(prefix + "0") + shortest(prefix + "1")

    candidates = shortest("0") + shortest("1")
    length = min(map(len, candidates))
    print("Кратчайшие коды — " + ", ".join(code for code in candidates if len(code) == length))


def binary_automaton():
    lower = integer("Минимальное N", 1)
    upper = integer("Максимальное N", lower, lower + 500000)
    print("Операции: +101 справа, 101+ слева, parity дописывает чётность суммы цифр,")
    print("reverse разворачивает строку, invert меняет 0 и 1, -1 удаляет последний бит.")
    print("Пример правила: +10 parity. Пустое правило оставляет запись без изменений.")
    rules = {}
    for parity in ("чётного", "нечётного"):
        tokens = ask("Последовательность операций для {} N".format(parity)).split()
        if len(tokens) > 50 or any(
            token not in {"parity", "reverse", "invert", "-1"}
            and not re.fullmatch(r"\+[01]{1,40}|[01]{1,40}\+", token)
            for token in tokens
        ):
            raise ValueError("Введи до 50 операций в указанном формате.")
        rules[parity == "нечётного"] = tokens
    result_min = integer("Минимальное R включительно", 0)
    result_max_raw = ask("Максимальное R включительно, или Enter для отсутствия верхней границы")
    result_max = int(result_max_raw) if result_max_raw else inf
    if result_max < result_min:
        raise ValueError("Максимум R должен быть не меньше минимума.")
    translation = str.maketrans("01", "10")
    total = skipped = 0
    min_n = max_n = min_r = max_r = None
    for number in range(lower, upper + 1):
        binary = format(number, "b")
        for token in rules[number % 2]:
            if token == "parity":
                binary += str(binary.count("1") % 2)
            elif token == "reverse":
                binary = binary[::-1]
            elif token == "invert":
                binary = binary.translate(translation)
            elif token == "-1":
                binary = binary[:-1]
            elif token.startswith("+"):
                binary += token[1:]
            else:
                binary = token[:-1] + binary
        if not binary:
            skipped += 1
            continue
        result = int(binary, 2)
        if result_min <= result <= result_max:
            if not total:
                min_n = number
                min_r = max_r = result
            max_n = number
            min_r = min(min_r, result)
            max_r = max(max_r, result)
            total += 1
    print("Подходящих N — {}.".format(total))
    if total:
        print("Минимальное N — {}, максимальное N — {}.".format(min_n, max_n))
        print("Минимальное R — {}, максимальное R — {}.".format(min_r, max_r))
    if skipped:
        print("Пропущены N с пустой итоговой записью — {}.".format(skipped))


def media_size():
    print("1 — изображение; 2 — звук.")
    mode = integer("Тип данных", 1, 2)
    if mode == 1:
        width = integer("Ширина в пикселях", 1)
        height = integer("Высота в пикселях", 1)
        colors = integer("Число цветов (0, если известна глубина)", 0)
        depth = (colors - 1).bit_length() if colors else integer("Бит на пиксель", 1)
        bits = width * height * depth
        print("Бит на пиксель — {}".format(depth))
    else:
        frequency = integer("Частота в Гц", 1)
        depth = integer("Глубина в битах", 1)
        channels = integer("Число каналов", 1)
        duration = integer("Длительность в целых секундах", 1)
        bits = frequency * depth * channels * duration
    print("Объём без сжатия — {} бит, {} целых байт с округлением вверх.".format(bits, (bits + 7) // 8))
    rate = integer("Скорость в бит/с для расчёта времени, или 0", 0)
    if rate:
        print("Время — {:.9g} с. Целых секунд с округлением вверх — {}.".format(
            bits / rate, (bits + rate - 1) // rate))


def word_count():
    alphabet = "".join(ask("Алфавит, например АБВГ или 012345").split())
    if not alphabet or len(set(alphabet)) != len(alphabet):
        raise ValueError("В алфавите должны быть разные символы.")
    length = integer("Длина слова", 1, 100)
    first = ask("Допустимые первые символы, или Enter для всех").replace(" ", "") or alphabet
    if set(first) - set(alphabet):
        raise ValueError("Все первые символы должны быть из алфавита.")
    distinguished = ask("Символ, число вхождений которого задано, или Enter")
    if distinguished and (len(distinguished) != 1 or distinguished not in alphabet):
        raise ValueError("Выбери ровно один символ из алфавита.")
    occurrences = integer("Точное число вхождений", 0, length) if distinguished else 0
    unique = integer("Все символы должны быть различными? 0/1", 0, 1)

    def arrangements(choices, positions):
        count = 1
        for offset in range(positions):
            available = choices - offset if unique else choices
            if available <= 0:
                return 0
            count *= available
        return count

    from math import factorial

    total = 0
    for symbol in set(first):
        if not distinguished:
            total += arrangements(len(alphabet) - unique, length - 1)
            continue
        special_left = occurrences - (symbol == distinguished)
        if not 0 <= special_left <= length - 1 or (unique and occurrences > 1):
            continue
        ordinary_left = length - 1 - special_left
        slots = factorial(length - 1) // (factorial(special_left) * factorial(ordinary_left))
        ordinary_choices = len(alphabet) - 1 - (unique and symbol != distinguished)
        total += slots * arrangements(ordinary_choices, ordinary_left)
    print("Количество слов — {}.".format(total))


def identifier_size():
    alphabet = integer("Число символов алфавита", 1)
    length = integer("Длина одного идентификатора", 1)
    count = integer("Число идентификаторов", 1)
    extra = integer("Дополнительные байты на запись, или 0", 0)
    symbol_bits = (alphabet - 1).bit_length()
    identifier_bytes = (length * symbol_bits + 7) // 8
    total = (identifier_bytes + extra) * count
    print("Бит на символ — {}. Байт на идентификатор — {}.".format(symbol_bits, identifier_bytes))
    print("Всего — {} байт. В целых Кбайт с округлением вверх — {}.".format(total, (total + 1023) // 1024))


def string_editor():
    data = ask("Исходная строка")
    condition = ask("Продолжать, пока встречается хотя бы одна из подстрок через пробел")
    needles = condition.split()
    if not needles:
        raise ValueError("Нужно указать хотя бы одну подстроку для условия.")
    print("Формат: старое -> новое. Пустая правая часть удаляет фрагмент.")
    print("Правила выполняются по порядку. Enter завершает ввод.")
    rules = []
    while True:
        raw = ask("Правило {}".format(len(rules) + 1))
        if not raw:
            break
        before, arrow, after = raw.partition("->")
        if not arrow or not before.strip():
            print("Пример записи: 111 -> 2")
            continue
        rules.append((before.strip(), after.strip()))
    if not rules:
        raise ValueError("Введи хотя бы одно правило.")
    print("1 — выполнить все подходящие замены за проход; 2 — только первую подходящую.")
    mode = integer("Режим", 1, 2)
    iterations = 0
    while any(needle in data for needle in needles):
        if iterations >= 20000 or len(data) > 100000:
            raise ValueError("Превышен лимит шагов или длины. Проверь правила и условие цикла.")
        previous = data
        for before, after in rules:
            if before in data:
                data = data.replace(before, after, 1)
                if mode == 2:
                    break
        if data == previous:
            raise ValueError("Условие цикла истинно, но строка не меняется.")
        iterations += 1
    print("Проходов — {}. Длина результата — {}.".format(iterations, len(data)))
    print("Результат — " + (data if len(data) <= 1000 else data[:1000] + "…"))
    if data and set(data) <= set("0123456789"):
        print("Сумма цифр — {}.".format(sum(map(int, data))))


def network():
    import ipaddress

    subnet = ipaddress.IPv4Network(ask("IPv4-адрес/маска, например 192.168.1.19/27"), strict=False)
    print("Адрес сети — {}. Последний адрес — {}.".format(subnet.network_address, subnet.broadcast_address))
    print("Всех адресов — {}. Узлов по правилам IPv4 (включая особенности /31 и /32) — {}.".format(
        subnet.num_addresses, subnet.num_addresses if subnet.prefixlen >= 31 else subnet.num_addresses - 2))
    raw = ask("Посчитать все адреса с точным числом единиц в двоичной записи, или Enter")
    if raw:
        from math import factorial

        ones = int(raw) - bin(int(subnet.network_address)).count("1")
        host_bits = 32 - subnet.prefixlen
        count = 0
        if 0 <= ones <= host_bits:
            count = factorial(host_bits) // (factorial(ones) * factorial(host_bits - ones))
        print("Подходящих адресов — {}".format(count))


def base_digits():
    number = integer("Число в десятичной системе", 0)
    base = integer("Основание новой системы", 2)
    digits = []
    while number:
        number, digit = divmod(number, base)
        digits.append(digit)
    digits = digits or [0]
    if base <= 36:
        alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        print("Запись — " + "".join(alphabet[digit] for digit in reversed(digits)))
    else:
        print("Цифры слева направо — " + " ".join(map(str, reversed(digits))))
    print("Длина — {}. Сумма цифр — {}.".format(len(digits), sum(digits)))
    print("Частоты цифр по их числовым значениям — " + ", ".join(
        "{} × {}".format(digit, frequency) for digit, frequency in sorted(Counter(digits).items())))


def read_moves():
    raw = ask("Ходы через пробел, например +1 +3 *2").split()
    if not raw or any(not re.fullmatch(r"[+*][0-9]+", token) for token in raw):
        raise ValueError("Введи команды вида +1 или *2.")
    moves = [(token[0], int(token[1:])) for token in raw]
    if any(number < (1 if op == "+" else 2) for op, number in moves):
        raise ValueError("Каждая команда должна увеличивать положительное число.")
    return moves


def apply_move(value, move):
    operation, operand = move
    return value + operand if operation == "+" else value * operand


def game():
    target = integer("Победа при числе камней не меньше", 2, 100000)
    piles = integer("Сколько куч", 1, 2)
    moves = read_moves()
    fixed = integer("Начальный размер первой кучи", 1, target - 2) if piles == 2 and target >= 3 else 0
    if piles == 2 and not fixed:
        raise ValueError("Для двух положительных куч порог должен быть выше 2.")
    upper = integer("Максимальное начальное S", 1, min(target - fixed - 1, 10000))
    lower = integer("Минимальное начальное S", 1, upper)
    print("Ходы одинаковые для обеих куч. Игрок 1 ходит первым.")
    if len(moves) > 6:
        raise ValueError("В этом режиме поддерживается до шести команд.")
    player = integer("Кто должен выиграть (1 или 2)", 1, 2)
    deadline = integer("Не позднее какого своего хода (1–3)", 1, 3)
    exact = integer("Исключить позиции, где можно гарантировать победу раньше (0/1)", 0, 1)
    bad_first = integer("Разрешить неудачный первый ход соперника (0/1)", 0, 1) if player == 2 else 0
    budget = 2 * deadline - (player == 1)

    def next_positions(position):
        for i, value in enumerate(position):
            for move in moves:
                yield position[:i] + (apply_move(value, move),) + position[i + 1:]

    @lru_cache(maxsize=50000)
    def wins(position, turns, own_turn):
        if sum(position) >= target:
            return not own_turn
        if not turns:
            return False
        results = (wins(next_pos, turns - 1, not own_turn) for next_pos in next_positions(position))
        return any(results) if own_turn else all(results)

    def qualifies(position, turns):
        if bad_first and turns > 0:
            return any(wins(next_pos, turns - 1, True) for next_pos in next_positions(position))
        return wins(position, max(0, turns), player == 1)

    values = []
    for value in range(lower, upper + 1):
        position = (fixed, value) if fixed else (value,)
        if qualifies(position, budget) and (not exact or not qualifies(position, budget - 2)):
            values.append(value)
    print("Подходящих S — {}.".format(len(values)))
    if values:
        print("Минимум — {}. Максимум — {}.".format(values[0], values[-1]))
        print("В порядке возрастания — " + " ".join(map(str, values[:50])))
        if len(values) > 50:
            print("Показаны первые 50.")


def scheduling():
    print("Строка: ID длительность [ID предшественников через пробел]. Enter завершает ввод.")
    durations = {}
    prerequisites = {}
    while True:
        fields = ask("Процесс {}".format(len(durations) + 1)).replace(",", " ").split()
        if not fields:
            break
        if len(fields) < 2 or fields[0] in durations or not fields[1].isdecimal():
            print("Нужны уникальный ID и целая неотрицательная длительность.")
            continue
        name, duration, *dependencies = fields
        durations[name] = int(duration)
        prerequisites[name] = [item for item in dependencies if item not in {"0", "-"}]
    if not durations:
        raise ValueError("Введи хотя бы один процесс.")
    unknown = {dependency for items in prerequisites.values() for dependency in items} - durations.keys()
    if unknown:
        raise ValueError("Неизвестные процессы: " + ", ".join(sorted(unknown)))
    schedule = {}
    remaining = dict(prerequisites)
    while remaining:
        ready = [name for name, deps in remaining.items() if all(dep in schedule for dep in deps)]
        if not ready:
            raise ValueError("В зависимостях есть цикл.")
        for name in ready:
            start = max((schedule[dep][1] for dep in remaining.pop(name)), default=0)
            schedule[name] = start, start + durations[name]
    print("ID    старт    конец")
    events = Counter()
    for name in durations:
        start, finish = schedule[name]
        print("{}    {}    {}".format(name, start, finish))
        events[start] += 1
        events[finish] -= 1
    active = peak = 0
    for time in sorted(events):
        active += events[time]
        peak = max(peak, active)
    print("Общее время — {}. Максимум одновременно активных — {}.".format(
        max(finish for start, finish in schedule.values()), peak))


def count_programs():
    start = integer("Начальное число", 1)
    finish = integer("Конечное число", start, start + 200000)
    moves = read_moves()
    required = set(map(int, ask("Обязательные значения через пробел, или Enter").split()))
    forbidden = set(map(int, ask("Запрещённые значения через пробел, или Enter").split()))
    if (required | {start, finish}) & forbidden or any(not start <= v <= finish for v in required):
        print("Ответ — 0.")
        return
    stops = sorted(required | {start, finish})
    result = 1
    for left, right in zip(stops, stops[1:]):
        ways = [0] * (right - left + 1)
        ways[0] = 1
        for value in range(left, right):
            if not ways[value - left]:
                continue
            for move in moves:
                updated = apply_move(value, move)
                if updated <= right and updated not in forbidden:
                    ways[updated - left] += ways[value - left]
        result *= ways[-1]
    print("Число программ — {}.".format(result))


def substring():
    raw = ask("Путь к UTF-8-файлу, или Enter для ввода текста").strip("\"")
    data = Path(raw).read_text(encoding="utf-8-sig").rstrip("\r\n") if raw else ask("Строка")
    symbol = ask("Символ, число вхождений которого ограничено")
    if len(symbol) != 1:
        raise ValueError("Нужен ровно один символ.")
    limit = integer("Максимальное число вхождений символа", 0)
    left = count = best_length = best_start = 0
    for right, character in enumerate(data):
        count += character == symbol
        while count > limit:
            count -= data[left] == symbol
            left += 1
        if right - left + 1 > best_length:
            best_length = right - left + 1
            best_start = left
    print("Максимальная длина — {}.".format(best_length))
    if best_length:
        print("Первое начало — позиция {} при нумерации с 1.".format(best_start + 1))


def number_mask():
    mask = ask("Маска из цифр, ? и *, например 12?3*5")
    if not re.fullmatch(r"[0-9?*]{1,40}", mask):
        raise ValueError("Допустимы цифры, ? и *. Длина маски — от 1 до 40.")
    divisor = integer("Делитель", 1)
    lower = integer("Нижняя граница включительно", 1, 10 ** 40 - 1)
    upper = integer("Верхняя граница включительно", lower, 10 ** 40 - 1)
    first = (lower + divisor - 1) // divisor * divisor
    if (upper - first) // divisor + 1 > 3000000:
        raise ValueError("Слишком много кратных для простого перебора. Уточни границы.")
    parts = re.sub(r"\*+", "*", mask).split("*")
    patterns = [re.compile(part.replace("?", "[0-9]")) for part in parts]

    def matches(digits):
        if len(parts) == 1:
            return patterns[0].fullmatch(digits) is not None
        start = len(parts[0])
        end = len(digits) - len(parts[-1])
        if start > end or not patterns[0].match(digits) or not patterns[-1].fullmatch(digits, end):
            return False
        for pattern in patterns[1:-1]:
            match = pattern.search(digits, start, end)
            if match is None:
                return False
            start = match.end()
        return True

    count = 0
    print("Число    частное")
    for value in range(first, upper + 1, divisor):
        if matches(str(value)):
            count += 1
            if count <= 100:
                print("{}    {}".format(value, value // divisor))
    print("Всего — {}. Показано — {}.".format(count, min(count, 100)))


SOLVERS = {
    1: graph, 2: truth_table, 4: prefix_codes, 5: binary_automaton, 7: media_size,
    8: word_count, 11: identifier_size, 12: string_editor, 13: network, 14: base_digits,
    19: game, 20: game, 21: game, 22: scheduling, 23: count_programs, 24: substring,
    25: number_mask,
}

SECTIONS = (
    (1, 5, "Графы, логика и двоичные коды"),
    (6, 10, "Исполнители, медиа и таблицы"),
    (11, 16, "Кодирование, IP и системы счисления"),
    (17, 18, "Файлы с числами и задачи по клеткам"),
    (19, 23, "Игры, процессы и программы исполнителя"),
    (24, 27, "Строки, маски и большие файлы"),
)


def accent(text):
    color = sys.stdout.isatty() and (os.name != "nt" or os.environ.get("WT_SESSION"))
    return "\033[1;36m" + text + "\033[0m" if color else text


def heading(text):
    print("\n" + accent(text))
    print("─" * 62)


def show_home():
    heading("ЕГЭ ПО ИНФОРМАТИКЕ")
    print("  Введи номер задания или найди его по теме.")
    for first, last, title in SECTIONS:
        print("  {:>2}–{:<2}   {}".format(first, last, title))
    print("─" * 62)
    print("  [?] Все задания         [*] Только калькуляторы")
    print("  [/] Поиск по теме       [demo] Пример с графом")
    print("  [0] Выход")


def show_catalog(numbers):
    selected = set(numbers)
    for first, last, name in SECTIONS:
        group = [number for number in range(first, last + 1) if number in selected]
        if not group:
            continue
        print("\n  " + accent(name))
        for number in group:
            mode = "калькулятор + инструкция" if number in SOLVERS else "инструкция"
            print("  {:>2}  {:<34}  {}".format(number, GUIDES[number][0], mode))
    print("\nВведи номер задания или /menu для главного меню.")


def search_catalog(query):
    words = query.lower().replace("ё", "е").split()
    if not words:
        show_home()
        return
    found = []
    for number, (title, guide) in GUIDES.items():
        haystack = (title + " " + guide).lower().replace("ё", "е")
        if all(word in haystack for word in words):
            found.append(number)
    if found:
        heading("Найдено заданий · {}".format(len(found)))
        show_catalog(found)
    else:
        print("По этой теме ничего не найдено. Попробуй другое слово или введи ?.")


def open_task(number):
    title, guide = GUIDES[number]
    heading("№{} · {}".format(number, title))
    print(fill(guide, width=69))
    solver = SOLVERS.get(number)
    if not solver:
        print("\nДля этого номера доступна инструкция. Введи другой номер или /menu.")
        return
    print("\n  Enter  Открыть калькулятор      0  Назад")
    if number == 1:
        print("   demo  Посмотреть пример")
    while True:
        action = ask("Действие").lower()
        if action == "0":
            return
        if action in {"", "1", "*"}:
            break
        if action in {"demo", "пример"} and number == 1:
            graph_demo()
        else:
            print("Нажми Enter для запуска или введи 0 для возврата.")
    heading("Калькулятор №{}".format(number))
    print("Во время ввода /menu возвращает в главное меню.\n")
    solver()
    print("\nВведи номер другого задания или /menu для главного меню.")


def main():
    show_home()
    while True:
        try:
            command = ask("\nВыбор").lower()
            if command in {"0", "выход"}:
                return
            if not command or command in {"меню", "menu"}:
                show_home()
                continue
            if command in {"?", "список"}:
                heading("Все 27 заданий")
                show_catalog(GUIDES)
                continue
            if command in {"*", "калькуляторы"}:
                heading("Задания с калькуляторами")
                show_catalog(SOLVERS)
                continue
            if command.startswith("/"):
                query = command[1:].strip() or ask("Тема или ключевое слово, например маска")
                search_catalog(query)
                continue
            if command in {"demo", "пример"}:
                heading("Пример · граф и таблица дорог")
                graph_demo()
                continue
            if not command.isdecimal() or int(command) not in GUIDES:
                print("Введи номер от 1 до 27, ? для списка или / для поиска.")
                continue
            open_task(int(command))
        except BackToMenu:
            show_home()
        except EOFError:
            return
        except KeyboardInterrupt:
            print("\nВвод прерван.")
            show_home()
        except (ValueError, OSError, SyntaxError, RecursionError) as exc:
            print("Проверь ввод. {}".format(exc))


if __name__ == "__main__":
    if "--help" in sys.argv:
        print("python ege.py — открыть меню. python ege.py --demo — пример с графом.")
    elif "--demo" in sys.argv:
        graph_demo()
    else:
        main()
