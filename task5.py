from itertools import combinations
from pathlib import Path


def solve(clauses, n):
    if any(not 1 <= abs(v) <= n for row in clauses for v in row):
        raise ValueError("Номер переменной вне диапазона")
    return _search(clauses, [0] * n)


def _search(clauses, bits):
    while clauses:
        shortest = min(clauses, key=len)
        if not shortest:
            return None
        if len(shortest) > 1:
            var = abs(shortest[0])
            for literal in (-var, var):
                model = _search(clauses + [[literal]], bits.copy())
                if model is not None:
                    return model
            return None
        literal = shortest[0]
        bits[abs(literal) - 1] = int(literal > 0)
        clauses = [[v for v in row if v != -literal]
                   for row in clauses if literal not in row]
    return bits


def save(path, clauses, n):
    lines = [f"p cnf {n} {len(clauses)}"]
    lines.extend(" ".join(map(str, row + [0])) for row in clauses)
    Path(path).write_text("\n".join(lines) + "\n", encoding="ascii")


def load(path):
    header = None
    clauses, row = [], []
    for line in Path(path).read_text(encoding="ascii").splitlines():
        fields = line.split()
        if not fields or fields[0] == "c":
            continue
        if fields[:2] == ["p", "cnf"]:
            if header is not None or len(fields) != 4:
                raise ValueError("Некорректный заголовок")
            header = tuple(map(int, fields[2:]))
            continue
        if header is None:
            raise ValueError("Отсутствует заголовок")
        for v in map(int, fields):
            if v == 0:
                clauses.append(row)
                row = []
            elif abs(v) > header[0]:
                raise ValueError("Неверная переменная")
            else:
                row.append(v)
    if row or not header or header[0] < 0 or len(clauses) != header[1]:
        raise ValueError("Некорректный файл DIMACS")
    return clauses, header[0]


def run(name, clauses, n):
    folder = Path("output")
    folder.mkdir(exist_ok=True)
    path = folder / (name + ".cnf")
    save(path, clauses, n)
    model = solve(*load(path))
    status = "UNSAT" if model is None else "SAT " + "".join(map(str, model))
    print(f"{path.name} ({n}, {len(clauses)}) {status}")
    return model


CLUES = {6: 3, 7: 1, 8: 1, 10: 1, 11: 0, 12: 0, 14: 1, 15: 0, 16: 0}
CHANGED = CLUES | {10: 0}


def exact(cells, k):
    if not 0 <= k <= len(cells):
        return [[]]
    upper = [[-x for x in group] for group in combinations(cells, k + 1)]
    lower = [list(group) for group in combinations(cells, len(cells) - k + 1)]
    return upper + lower


def board(clues, active=None, height=4, width=4):
    clauses = [[-i] for i in clues]
    for i in clues if active is None else active:
        r, c = divmod(i - 1, width)
        hidden = []
        for j in range(1, height * width + 1):
            u, v = divmod(j - 1, width)
            if j not in clues and max(abs(r - u), abs(c - v)) == 1:
                hidden.append(j)
        clauses.extend(exact(hidden, clues[i]))
    return clauses


def block(bits):
    return [-i if bit else i for i, bit in enumerate(bits, 1)]


def conflicts(clues):
    found = []
    for size in range(1, len(clues) + 1):
        for group in combinations(clues, size):
            if any(s.issubset(group) for s in found):
                continue
            if solve(board(clues, group), 16) is None:
                found.append(set(group))
    return found


def label(i):
    r, c = divmod(i - 1, 4)
    return str(r + 1) + "абвг"[c]


def main():
    clauses = board(CLUES)
    bits = run("field", clauses, 16)
    if bits is None:
        raise ValueError("Исходное поле не имеет решения")
    print("Мины:", *(label(i) for i, bit in enumerate(bits, 1) if bit))
    run("unique", clauses + [block(bits)], 16)
    run("changed", board(CHANGED), 16)
    for group in conflicts(CHANGED):
        print("Минимальный конфликт:", *(label(i) for i in sorted(group)))


if __name__ == "__main__":
    main()
