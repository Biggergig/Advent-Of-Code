def main(input):
    trees = set()
    rows = []
    for y, row in enumerate(input.splitlines()):
        rows.append([])
        for x, v in enumerate(row):
            if v == "#":
                trees.add(x + y * 1j)
                rows[-1].append(x + y * 1j)

    p1ans = 0

    for row in rows:
        for i, p1 in enumerate(row):
            for j, p2 in enumerate(row[i + 1 :]):
                sidelen = p2 - p1
                if (p1 + sidelen * 1j in trees) and (p2 + sidelen * 1j in trees):
                    p1ans += 1

    ordered_points = []
    for r in rows:
        ordered_points.extend(r)
    p2_ans = 0
    for i, p1 in enumerate(ordered_points):
        for j, p2 in enumerate(ordered_points[i + 1 :]):
            sidelen = p2 - p1
            if (p1 + sidelen * 1j in trees) and (p2 + sidelen * 1j in trees):
                p2_ans += 1

    return p1ans, p2_ans // 2  # I'm so sorry for my inconsistency lmao
