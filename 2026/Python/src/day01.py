from collections import Counter

def main(input):
    c = Counter(input.splitlines())
    p1 = 1
    p2 = 1
    for v,_ in c.most_common(3):
        p1*=int(v)
    for v,_ in c.most_common()[-3:]:
        p2*=int(v)

    return p1, p2