from collections import Counter

def main(input):
    letters = "roygbv"
    pos = {c: i for i, c in enumerate(letters)}

    def dist(a, b):
        if pos[b] > pos[a]:
            return pos[b] - pos[a]
        else:
            return pos[b] + len(letters) - pos[a]

    p1 = 0
    prev = "r"
    for c in input:
        p1 += dist(prev, c)
        prev = c

    C = Counter(input)

    prev = "r"
    order = "rvbgyo"  # greedy ordering in max dist sort
    p2 = C["r"] * 6  # len of input
    for l in order[1:]:
        if C[l]:
            p2 += dist(prev, l) + 6 * (C[l] - 1)
            prev = l
    return p1, p2
