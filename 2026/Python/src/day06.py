from collections import defaultdict, deque
from sympy import symbols, Eq, solve

def main(input):

    G = defaultdict(set)
    def all_s_away_nodes(start, s):
        dists = {}
        q = deque([(start, 0)])
        while q:
            n,dist = q.popleft()
            if dist > s: continue
            if n in dists: continue # already seen
            dists[n] = dist
            if dist == s: continue
            for e in G[n]:
                if e not in dists:
                    q.append((e, dist+1))
        return {n for n,d in dists.items() if d == s}


    for l in input.splitlines():
        n, rhs = l.split('-')
        for e in rhs.split(','):
            n,e=int(n),int(e)
            G[n].add(e)
            G[e].add(n)
    
    side_len = int(len(G) ** .5)
    # if we have a side len of s in form 2n+1
    # need to take n steps down to get to middle row, then another n steps to get to center
    # so need 2n or s-1 steps to get to center
    
    corners = [n for n,edges in G.items() if len(edges) == 2]
    # print(corners)
    p1_candidates = [all_s_away_nodes(c, side_len-1) for c in corners]
    p1 = p1_candidates[0]
    for st in p1_candidates:
        p1 &= st
    p1,=p1 # lmao

    # p2 - redundant code but it's ok lol
    # I'm taking the 2 opposite corner points, finding the distances to each of the nodes 1,2,3
    # with this I can find their relative points in this grid


    transform_coords = [(47,30), (29,59), (56,35)]
    answer_node = 2026
    if side_len == 3: # hard code for test case
        transform_coords = [(11,20), (10,22), (12,20)]
        answer_node = 7

    transform_coords = {i+1:x+1j*y for i,(x,y) in enumerate(transform_coords)}

    def get_dists(a):
        dists = {}
        q = deque([(a, 0)])
        while q:
            n,dist = q.popleft()
            if n in dists: continue # already seen
            dists[n] = dist
            for e in G[n]:
                if e not in dists:
                    q.append((e, dist+1))
        return dists

    # 0,0 corner will be corners[0]
    corner_0_0 = corners[0]
    corner_0_0_dists = get_dists(corner_0_0)
    # n,0 corner is farthest point
    corner_n_n = max(corner_0_0_dists.items(), key = lambda a: a[1])[0]
    corner_0_n = next((c for c in corners if c not in (corner_0_0, corner_n_n)))
    corner_0_n_dists = get_dists(corner_0_n)
    
    def get_pos(a):
        # return the vector required to get from a to b
        dist_00 = corner_0_0_dists[a]
        dist_0n = corner_0_n_dists[a]

        n = side_len - 1
        # we can always assume 0<=x,y<=n since within square, so no need for abs value
        # x + y = dist_00
        # (n-x) + (n-y) = dist_nn (update we can't use this lol)
        # x + (n-y) = dist_0n
        # 2x + n = dist_00 + dist_0n
        x = (dist_00 + dist_0n - n)/2
        assert x == int(x)
        x = int(x)
        y = dist_00 - x

        return x + 1j*y # using imag for vec math

    positions = {n: get_pos(n) for n in (1,2,3,answer_node)}

    # OK I THINK THIS IS THE RIGHT SOLUTION AND I HAVE THAT DAWG IN ME (linalg)
    # transformation matrix is something like
    # [x][a b] = [i]
    # [y][c d]   [j]
    # where (x,y) is old coords, and (i,j) are new coords), we solve for a,b,c,d and we win
    # but 4 unknowns and only 3 eq because of 3 reference points? but also each point gives 2 eq so maybe ok
    # update - this would work IF it wasn't for shifts I think, so I need to figure out some way of handling that
    # maybe I instead calculate the transformation on the relative vectors themselves, and then apply that from point A?

    def get_xy(i:complex):
        return map(int, (i.real, i.imag))


    old_vec = []
    new_vec = []
    for a,b in ((1,2), (1,3)):
        old_vec.append(positions[b]-positions[a])
        new_vec.append(transform_coords[b]-transform_coords[a])

    # I could do the math, OORRRRR throw it into a sat solver lmao
    eqs = []
    a,b,c,d = symbols('a,b,c,d')
    for v1,v2 in zip(old_vec, new_vec):
        x,y = get_xy(v1)
        i,j = get_xy(v2)
        # print(f"{x}a + {y}b = {i}")
        # print(f"{x}c + {y}d = {j}")
        eqs.append(Eq(x*a + y*b, i))
        eqs.append(Eq(x*c + y*d, j))
    # print(eqs)
    
    sol = solve(eqs, (a,b,c,d))

    x,y = get_xy(positions[answer_node] - positions[1])
    vec_1_t = complex(x*sol[a] + y*sol[b], x*sol[c] + y*sol[d])
    
    target_coord = vec_1_t+transform_coords[1]
    tx,ty = get_xy(target_coord)

    return p1, f"{tx},{ty}"

    # ---- failed sols ---- 

    # # TECHNICALLY all 3 points could be colinear, so safe bet would be transform the corners - and maybe that's actually way smarter ngl for making math easier
    # # fuck it I'm just gonna hard code the flips because not colinear
    # vec_1_to_2 = positions[2] - positions[1]
    # vec_1_to_target = positions[answer_node] - positions[1]
    # print(f"{vec_1_to_2=}")
    # print(f"{vec_1_to_target=}")
    # # in both sets of transform coords, a->b is -x,+y
    # if vec_1_to_2.real > 0:
    #     vec_1_to_target -= vec_1_to_target.real * 2
    # if vec_1_to_2.imag < 0:
    #     vec_1_to_target -= vec_1_to_target.imag * 2
    # print(vec_1_to_target + transform_coords[1])
    # # nvm this doesn't work, since doesn't handle rotations
    
    # why don't I try to find the corner coords? I know the distance from each coord can't I do the same coord finder w/ distance known?


    # manual debug
    # print("we are saying",corner_0_0,"is at (0,0) and",corner_0_n,f"is at (0,{side_len-1})")
    """
    For test case: (final answer should be 12,22)
        we are saying 7 is at (0,0) and 4 is at (2,2)
        to find pos_1 (2,1)
        d0 = 3, dn = 1
        2 + 1 = 3
        (2-2) + (2-1) = 1
        So this works, but are these linearly independent?
        take eq 2: (n-x) + (n-y) = dn
        2n - (x+y) = dn
        shit this doesn't work because this isn't continuous, so it isn't a "circle" but rather a flat plane and so full line of solutions
        Solution is use adjacent points bc then intersecting lines
    """

