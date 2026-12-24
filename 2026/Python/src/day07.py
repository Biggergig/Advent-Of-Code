from collections import defaultdict
from itertools import combinations
def main(input):
    # Kinda making a sat solver, or a (not necessarily DA)G
    class Loc:
        indent = 0
        def __init__(self):
            self.eqs = []
            # eqs can take the form of 
            # offset a, V
            # edge b, c (solve for a)
            # middle a, c (solve for b)
            self.pos = None
            self.name = None
            self.alias = []

        def registerEq(self, cmd, *args):
            self.eqs.append((cmd,*args))

        def solve(self, seen = None):
            seen = seen or set()
            seen = seen | set(self.alias) # be careful not to pass same object
            def debug(*args, **kwargs):
                print(" "*Loc.indent,end='')
                print(*args,**kwargs)

            debug(f"Trying to solve for {self.name} ({len(self.eqs)} eqs)")
            Loc.indent+=1
            if self.pos is not None:
                debug(f"{self.name}={self.pos}")
                Loc.indent-=1
                return self.pos
            for i,(cmd, a, b) in enumerate(self.eqs):
                if a in seen or b in seen: continue
                debug(f"using {self.name} eq {i}: {cmd} {a} {b}")
                if cmd == 'offset':
                    if G[a].solve(seen) is not None:
                        debug(f"{self.name}={a}+{b}")
                        self.pos = G[a].solve(seen) + b
                elif cmd == 'middle':
                    if G[a].solve(seen) is not None and G[b].solve(seen) is not None:
                        debug(f"{self.name}= middle {a} and {b}")
                        self.pos = (G[a].solve(seen) + G[b].solve(seen))/2
                elif cmd == 'edge':
                    if G[a].solve(seen) is not None and G[b].solve(seen) is not None:
                        debug(f"{self.name}= edge from {b}->{a}")
                        self.pos = (G[a].solve(seen)*2 - G[b].solve(seen))
                elif cmd == "equals":
                    self.pos = a
                    debug(f"{self.name} is at {self.pos}")

                if self.pos is not None: return self.pos
            debug("No equation worked for",self.name)
            Loc.indent-=1
            return None # no eq worked

        def __repr__(self):
            return f"<{self.pos or [' '.join(map(str,eq)) for eq in self.eqs]}>"
        def __str__(self):
            return self.name or "N/A"

    G = defaultdict(Loc)
    edges = defaultdict(set)
    middles = defaultdict(set)

    for l in input.splitlines():
        rhs: list[str]
        lhs: str
        lhs, _, *rhs = l.split()
        if rhs[0] == 'at':
            G[lhs].registerEq("equals",eval(f"complex({rhs[1]})"),None)
        elif rhs[1] == 'from':
            x,y = map(int,rhs[0].split(','))
            dx = x + 1j*y
            a,b = lhs, rhs[2]
            G[a].registerEq("offset", b, dx)
            G[b].registerEq("offset", a, -dx)
        else:
            _,a,_,c = rhs
            b = lhs
            G[b].registerEq("middle", a, c)
            G[a].registerEq("edge", b, c)
            G[c].registerEq("edge", b, a)

            middles[frozenset((a,c))].add(b)
            edges[(a,b)].add(c)
            edges[(c,b)].add(a)

    for k,n in G.items(): # Name them all
        n.name = k
        n.alias = [k]

    for eqs in middles.values():
        if len(eqs)<=1: continue
        eqs = [G[v] for v in eqs]
        true_node = eqs[0]
        # print('consolidating into',true_node.name, true_node)
        for dup in eqs[1:]:
            # print("taking from",dup.name,"with eqs",dup.eqs)
            true_node.eqs.extend(dup.eqs)
            true_node.alias.append(dup.name)
        # print(true_node, "after combining all")
        true_node.name = min(true_node.alias)+"*"
        
        for n in eqs:
            G[n.name] = true_node # make them all point at the same node

    for eqs in edges.values():
        if len(eqs)<=1: continue
        eqs = [G[v] for v in eqs]
        true_node = eqs[0]
        # print('consolidating into',true_node.name, true_node)
        for dup in eqs[1:]:
            # print("taking from",dup.name,"with eqs",dup.eqs)
            true_node.eqs.extend(dup.eqs)
            true_node.alias.append(dup.name)
        # print(true_node, "after combining all")
        
        for n in eqs:
            G[n.name] = true_node # make them all point at the same node
    def realname(name): return G[name].name
    print("---transitive---")
    for n in G.values():
        middles = [[realname(eq[1]),realname(eq[2])] for eq in n.eqs if eq[0] == 'middle']
        edges = [[realname(eq[1]),realname(eq[2])] for eq in n.eqs if eq[0] == 'edge']
        for m1,m2 in middles:
            for a1, a2 in edges:
                for b1, b2 in edges:
                    if (a1,a2) == (b1,b2): continue
                    if a1 == m1 and b1 == m2:
                        print("middle is also",a2,b2)
                        n.registerEq("middle",a2,b2)
                    if a2 == m1 and b2 == m2:
                        print("middle is also",a1,b1)
                        n.registerEq("middle",a1,b1)
        print(n, middles, edges)
    print('----')

    def tostr(c):
        return ",".join(map(str,map(int,(c.real, c.imag))))
    xpos = G['X'].solve()
    print("X pos:",xpos)
    print()
    print("Nodes:")
    for n in set(G.values()):
        if len(n.alias)>1:
            print(n.name, n.alias, n.eqs)
        else:
            print(n.name, n.eqs)
    print()
    return xpos, None
    # maybe something with colinear groups to reduce search space?

    # print(G['X'])
    # return tostr(G['SHOVEL'].solve(us='SHOVEL')), tostr(G['X'].solve(us='X'))


    # class Eq:
    #     var_eqs = defaultdict(list)
    #     solved_vars = {} # Holds all already solved vars
    #     def __init__(self, line):
    #         self.vars = []
    #         self.vals = []
    #         lhs, _, *rhs = line.split()

    #         # if we have an assignment, hardcoded expression
    #         if rhs[0] == 'at':
    #             self.vars = [lhs]
    #             Eq.solved_vars[lhs] = complex(*map(int,rhs[1].split(',')))
    #         elif rhs[0] == 'between':
    #             self.deps+=[rhs[1],rhs[3]]

    #         for v in self.vars:
    #             Eq.var_eqs[v].append(self)

    #     def solve(self, var):
    #         if var in Eq.solved_vars: # If we've already solved it, call it a day
    #             return Eq.solved_vars[var]
            
            

    # class Node:
    #     G = {}
    #     def __init__(self, line):
    #         self.name, _, *rhs = line.split()
    #         self.pos = None
    #         self.rel = None
    #         self.deps = []

    #         if rhs[0] == 'at':
    #             self.pos = complex(*map(int,rhs[1].split(',')))
    #         elif rhs[0] == 'between':
    #             self.deps+=[rhs[1],rhs[3]]
    #         else:
    #             self.rel = complex(*map(int,rhs[0].split(',')))
    #             self.deps.append(rhs[2])
            
    #         Node.G[self.name] = self


    #     def __repr__(self):
    #         return "<"+self.name+">"

    #     def getPosLoud(self, indent = 0):
    #         if self.pos:
    #             print(" "*indent, self.name,"already knew value")
    #             return self.pos
    #         if len(self.deps) == 1:
    #             print(" "*indent, self.name,"getting value from",self.deps[0])
    #             self.pos = Node.G[self.deps[0]].getPosLoud(indent+1) + self.rel
    #         else:
    #             print(" "*indent, self.name,"getting value from middle of",self.deps[0], "and", self.deps[1])
    #             self.pos = sum(Node.G[n].getPosLoud(indent+1) for n in self.deps) / 2
    #         return self.pos

    #     def getPos(self):
    #         if self.pos:
    #             return self.pos
    #         if len(self.deps) == 1:
    #             self.pos = Node.G[self.deps[0]].getPos() + self.rel
    #         else:
    #             self.pos = sum(Node.G[n].getPos() for n in self.deps) / 2
    #         return self.pos
    #     def getPosStr(self):
    #         pos = self.getPos()
    #         x = int(pos.real)
    #         y = int(pos.imag)
    #         return f"{x},{y}"


    # for l in input.splitlines():
    #     Node(l)

    # print(Node.G['X'].getPosLoud())
    
    # return Node.G['SHOVEL'].getPosStr(), None#Node.G['X'].getPosStr()