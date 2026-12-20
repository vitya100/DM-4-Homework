import sys


def literal(token):
    token = token.replace("¬", "-").replace("!", "-")
    name = token.removeprefix("-")
    if name.isascii() and name.isdigit() and int(name) > 0:
        return int(token)
    if len(name) == 1 and name.isascii() and name.isalpha():
        value = ord(name.upper()) - ord("A") + 1
        return -value if token.startswith("-") else value
    raise ValueError(f"Недопустимый литерал: {token}")


def clause(tokens):
    if tokens in (["0"], ["□"]):
        return set()
    if not tokens:
        raise ValueError("Для пустого дизъюнкта введите 0")
    return {literal(t) for t in tokens}


def check(rows, i, j, pivot, result):
    if not (1 <= i <= len(rows) and 1 <= j <= len(rows)):
        return "Нет такой строки"
    a, b = rows[i - 1], rows[j - 1]
    if a is None or b is None:
        return "Ссылка на ошибочный шаг"
    if pivot not in a or -pivot not in b:
        return "Нет указанной пары противоположных литералов"
    if (a - {pivot}) | (b - {-pivot}) != result:
        return "Неверная резольвента"
    return None


def read_line(prompt):
    if sys.stdin.isatty():
        return input(prompt).split()
    return input().split()


def count(prompt, minimum):
    fields = read_line(prompt)
    if len(fields) != 1 or not fields[0].isdecimal() or int(fields[0]) < minimum:
        raise ValueError(f"Введите целое число от {minimum}")
    return int(fields[0])


def main():
    n = count("Число дизъюнктов: ", 1)
    rows = [clause(read_line(f"{i}. ")) for i in range(1, n + 1)]
    steps = count("Число шагов: ", 0)
    for k in range(n + 1, n + steps + 1):
        fields = read_line(f"{k}. Родители, литерал, результат: ")
        try:
            if len(fields) < 4 or not all(v.isdecimal() for v in fields[:2]):
                raise ValueError("Укажите две строки, литерал и результат")
            i, j = map(int, fields[:2])
            pivot = literal(fields[2])
            result = clause(fields[3:])
            error = check(rows, i, j, pivot, result)
        except ValueError as exc:
            error = str(exc)
        rows.append(None if error else result)
        print(k, f"ERROR — {error}" if error else "OK")

    accepted = None not in rows and rows[-1] == set()
    print("Вывод принят" if accepted else "Вывод отклонён")
    return 0 if accepted else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except EOFError:
        sys.exit("Ошибка: не все строки введены")
    except ValueError as exc:
        sys.exit(f"Ошибка: {exc}")
