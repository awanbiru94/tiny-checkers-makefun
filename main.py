import json, os, sys, urllib.request, urllib.error
U = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
def post(p, b):
    r = urllib.request.Request(U + p, data=json.dumps(b).encode(),
        headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(r) as x: return json.load(x)
    except urllib.error.HTTPError as e: sys.exit(f"{p} {e.code}")
def fr(i):
    r, k = divmod(i, 4); return (k * 2 + (r & 1), r)
def idx(f, r):
    return r * 4 + f // 2 if 0 <= f < 8 and 0 <= r < 8 and (f + r) % 2 == 0 else -1
OWN = {"b": "bB", "w": "wW"}; FOE = {"b": "wW", "w": "bB"}
def jumps(bd, i, p, path, out):
    f, r = fr(i); up = 1 if p == "b" else -1
    dirs = [(1, up), (-1, up)] if p in "bw" else [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    grew = False
    for df, dr in dirs:
        mid = idx(f + df, r + dr); land = idx(f + 2 * df, r + 2 * dr)
        if land < 0 or bd[land] != "." or bd[mid] not in FOE[p.lower()]: continue
        grew = True
        nb = bd[:]; nb[i] = "."; nb[mid] = "."; nb[land] = p
        if p in "bw" and fr(land)[1] in (0, 7):
            nb[land] = p.upper(); out.append(path + [land])
        else: jumps(nb, land, p, path + [land], out)
    if not grew and len(path) > 1: out.append(path)
def moves(bd, side):
    caps = []
    for i, p in enumerate(bd):
        if p in OWN[side]: jumps(bd, i, p, [i], caps)
    if caps: return caps
    out = []; up = 1 if side == "b" else -1
    for i, p in enumerate(bd):
        if p not in OWN[side]: continue
        f, r = fr(i)
        dirs = [(1, up), (-1, up)] if p in "bw" else [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        for df, dr in dirs:
            j = idx(f + df, r + dr)
            if j >= 0 and bd[j] == ".": out.append([i, j])
    return out
def apply(bd, mv):
    bd = bd[:]; p = bd[mv[0]]; bd[mv[0]] = "."
    for a, c in zip(mv, mv[1:]):
        fa, ra = fr(a); fc, rc = fr(c)
        if abs(fc - fa) == 2: bd[idx((fa + fc) // 2, (ra + rc) // 2)] = "."
    if p in "bw" and fr(mv[-1])[1] in (0, 7): p = p.upper()
    bd[mv[-1]] = p; return bd
def ev(bd):
    s = 0
    for i, p in enumerate(bd):
        if p == ".": continue
        r, f = i // 4, fr(i)[0]; mid = 3 if 2 <= f <= 5 else 0
        if p == "b": s += 100 + r * 5 + mid
        elif p == "B": s += 285 + mid
        elif p == "w": s -= 100 + (7 - r) * 5 + mid
        else: s -= 285 + mid
    return s
NODES = [0]; CAP = 14000
class Out(Exception): pass
def search(bd, side, depth, alpha, beta, ply):
    NODES[0] += 1
    if NODES[0] > CAP: raise Out
    mv = moves(bd, side)
    if not mv: return -100000 + ply
    if depth <= 0:
        if any(abs(fr(m[1])[0] - fr(m[0])[0]) == 2 for m in mv): depth = 1
        else:
            v = ev(bd); return v if side == "b" else -v
    best = -10 ** 9; mv.sort(key=lambda m: -len(m))
    for m in mv:
        v = -search(apply(bd, m), "w" if side == "b" else "b", depth - 1, -beta, -alpha, ply + 1)
        if v > best: best = v
        if v > alpha: alpha = v
        if alpha >= beta: break
    return best
def parse(s):
    return [idx(ord(s[i]) - 97, int(s[i + 1]) - 1) for i in range(0, len(s), 2)]
def choose(pos, legal):
    bd = list(pos.split()[0]); side = pos.split()[1]
    cand = [(s, parse(s)) for s in legal]
    cand = [(s, m) for s, m in cand if all(x >= 0 for x in m)]
    if not cand: return legal[0]
    if len(cand) == 1: return cand[0][0]
    best_s = cand[0][0]; NODES[0] = 0; depth = 1
    try:
        while depth <= 14:
            cur_s, cur_v = best_s, -10 ** 18
            for s, m in cand:
                v = -search(apply(bd, m), "w" if side == "b" else "b", depth - 1, -10 ** 9, 10 ** 9, 1)
                if v > cur_v: cur_s, cur_v = s, v
            best_s = cur_s; depth += 1
    except Out: pass
    return best_s
while True:
    g = post("/game", {})
    if g.get("status") == "done": break
    post("/move", {"game": g["game"], "move": choose(g["position"], g["legal_moves"])})
