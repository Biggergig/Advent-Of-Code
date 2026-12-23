def main(input):

    def append(num, A): return num*10 + A
    def multiply(num, A): return num * A
    def divide(num, A): return num // A
    def replace(num, A, B): return int(str(num).replace(A,B))
    def octal(num): return int(oct(num)[2:])
    def backspace(num): return num//10

    button_fns = []
    for btn in input.split():
        btn = btn[1:-1]
        if '*' in btn:
            button_fns.append(lambda num, A=int(btn[1:]): multiply(num, A))
        elif '/' in btn:
            button_fns.append(lambda num, A=int(btn[1:]): divide(num, A))
        elif '->' in btn:
            A,B = btn.split('->')
            button_fns.append(lambda num, A=A, B=B: replace(num, A, B))
        elif 'oct' in btn:
            button_fns.append(octal)
        elif 'bksp' in btn:
            button_fns.append(backspace)
        else:
            button_fns.append(lambda num, A=int(btn): append(num, A))

    q = [0]
    reachable = {0}
    for _ in range(3):
        next_q = []
        for n in q:
            reachable.add(n)
            for button in button_fns:
                next_q.append(button(n))
                reachable.add(button(n))

        q = next_q

    s = [0]
    all_reachable = set()
    while s:
        n = s.pop()
        if n > 9999 or n in all_reachable:
            continue
        all_reachable.add(n)
        for button in button_fns:
            potential = button(n)
            if potential <= 9999 and potential not in all_reachable:
                s.append(potential)
    return sum(reachable), sum(all_reachable)