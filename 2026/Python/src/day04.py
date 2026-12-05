def main(input):

    def solve_p1(barcode):
        size = 1
        while True:
            pat = list(barcode[:size])
            for i, c in enumerate(barcode):
                if pat[i % len(pat)] == "?":
                    pat[i % len(pat)] = c
                if c != "?" and pat[i % len(pat)] != c:
                    break
            else:
                return len(pat)  # , pat
            size += 1

    p1 = 0
    for l in input.splitlines():
        p1 += solve_p1(l)

    return p1, solve_p1("".join(input.splitlines()))
