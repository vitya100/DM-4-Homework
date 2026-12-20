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


def xor(x, y, z):
    return [[x, y, -z], [x, -y, z], [-x, y, z], [-x, -y, -z]]


def disj(x, y, z):
    return [[-x, z], [-y, z], [x, y, -z]]


def conj(x, y, z):
    return [[x, -z], [y, -z], [-x, -y, z]]


def miter(fixed=False):
    clauses = [[-5], [12]]
    for i in range(4):
        shifted = i + 1 if i < 3 else 5
        other = i + 1
        if fixed:
            other = 13 + i
            clauses.extend(conj(i + 1, -5 if i < 3 else 5, other))
        clauses.extend(xor(shifted, other, 6 + i))
    clauses.extend(disj(6, 7, 10))
    clauses.extend(disj(8, 9, 11))
    clauses.extend(disj(10, 11, 12))
    return clauses


def main():
    model = run("shift", miter(), 12)
    if model is not None:
        x = sum(bit << i for i, bit in enumerate(model[:4]))
        shifted = ((x << 1) & 15) >> 1
        print(f"Контрпример: {x:04b} → {shifted:04b}")
    run("mask", miter(True), 16)


if __name__ == "__main__":
    main()
