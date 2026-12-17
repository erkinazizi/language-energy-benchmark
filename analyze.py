#!/usr/bin/env python3
"""Primary: data/mac_raw_data.csv (measured energy). Replication: data/vm_raw_data.csv (CPU time only)."""
import json, numpy as np, pandas as pd, os
from scipy import stats
f = lambda a, b: a if os.path.exists(a) else b
L = ["C++", "Java", "Python"]; W = ["nbody", "matmul", "sieve", "quicksort", "hashmap"]; PAIRS = (("Java","C++"),("Python","C++"),("Python","Java"))
def load(p):
    d = pd.read_csv(p); d = d[d.block > 0].copy(); d["cpu"] = d.user_s + d.sys_s; d["E"] = d.energy_J.where(d.energy_J > 0, 0.0); return d
D = {"mac": load(f("data/mac_raw_data.csv", "raw_data.csv")), "vm": load(f("data/vm_raw_data.csv", "vm.csv"))}
ci = lambda x: float(stats.t.ppf(.975, len(x)-1)*np.std(x, ddof=1)/np.sqrt(len(x)))
gm = lambda x: float(np.exp(np.mean(np.log(x))))
R = {"main": {}, "ratio": {}, "pair": {}, "fried": {}, "abl": {}, "scal": {}, "steady": {}, "zero": {}}
for P, d in D.items():
    m = d[d.phase == "main"]; rng = np.random.default_rng(20261216)
    v = lambda w, l, c: m[(m.workload == w) & (m.config == l)].sort_values("block")[c].to_numpy()
    cols = ["E", "cpu", "wall_s"] if P == "mac" else ["cpu", "wall_s"]
    R["main"][P] = {w: {l: {c: [float(v(w,l,c).mean()), ci(v(w,l,c)), float(np.std(v(w,l,c), ddof=1)/v(w,l,c).mean()*100), float(np.median(v(w,l,c)))] for c in cols+["maxrss_bytes"]} for l in L} for w in W+["empty"]}
    for c in cols:
        for a, b in PAIRS:
            B = []; pt = []
            for w in W:
                x, y = v(w,a,c), v(w,b,c); i = rng.integers(0, len(x), (10000, len(x))); q = x[i].mean(1)/y[i].mean(1); B.append(q); pt.append(x.mean()/y.mean())
                R["ratio"][f"{P}|{c}|{a}/{b}|{w}"] = [float(pt[-1]), *map(float, np.percentile(q, [2.5, 97.5]))]
            R["ratio"][f"{P}|{c}|{a}/{b}|geomean"] = [gm(pt), *map(float, np.percentile(np.exp(np.mean(np.log(B), 0)), [2.5, 97.5]))]
            R["ratio"][f"{P}|{c}|{a}/{b}|median"] = gm([np.median(v(w,a,c))/np.median(v(w,b,c)) for w in W])
    c = cols[0]; T = []
    for w in W:
        R["fried"][f"{P}|{w}"] = float(stats.friedmanchisquare(*[v(w,l,c) for l in L]).pvalue)
        for a, b in PAIRS:
            x, y = v(w,a,c), v(w,b,c); T.append([w, f"{a}/{b}", float(stats.wilcoxon(x, y).pvalue), float(np.sign(x[:,None]-y[None]).mean())])
    run = 0
    for r, i in enumerate(np.argsort([t[2] for t in T])): run = max(run, min(1, T[i][2]*(len(T)-r))); T[i].append(float(run))
    R["pair"][P] = T
    ab = d[d.phase == "ablation"]; R["abl"][P] = {f"{c_}|{w}": {k: [float(x[k].mean()), ci(x[k])] for k in cols} for (c_, w), x in ab.groupby(["config", "workload"])}
    sc = pd.concat([d[d.phase == "scaling"], m[m.workload.isin(["nbody", "quicksort"])]]); R["scal"][P] = {}
    for (w, l, n), x in sc.groupby(["workload", "config", "size"]): R["scal"][P].setdefault(w, {}).setdefault(l, []).append({"n": int(n), **{k: [float(x[k].mean()), ci(x[k])] for k in cols}})
M = R["main"]["mac"]; A = R["abl"]["mac"]
# steady-power check: CPU time x power of a long-running configuration of the same language and workload
pw = {w: {"C++": A["C++ -O0|"+w]["E"][0]/A["C++ -O0|"+w]["cpu"][0], "Java": A["Java -Xint|"+w]["E"][0]/A["Java -Xint|"+w]["cpu"][0], "Python": M[w]["Python"]["E"][0]/M[w]["Python"]["cpu"][0]} for w in W}
st = {w: {l: pw[w][l]*M[w][l]["cpu"][0] for l in L} for w in W}
R["steady"] = {"power": pw, "E": st, "ratio": {f"{a}/{b}": [*[st[w][a]/st[w][b] for w in W], gm([st[w][a]/st[w][b] for w in W])] for a, b in PAIRS}}
d = D["mac"]; R["zero"] = {f"{w}|{n}": [int(x.energy_J.le(0).sum()), len(x)] for (w, n), x in d[(d.config == "C++") & (d.phase != "build")].groupby(["workload", "size"])}
json.dump(R, open("results.json", "w"), indent=1)
if __name__ == "__main__":
    for P in D:
        print("==", P)
        for w in W+["empty"]:
            for l in L: print(f"{w:10}{l:7}", {k: [round(z, 4) for z in x] for k, x in R["main"][P][w][l].items() if k != "maxrss_bytes"}, round(R["main"][P][w][l]["maxrss_bytes"][0]/1e6, 1))
        print("pairs", [(t[0], t[1], round(t[3],2), f"{t[4]:.1e}") for t in R["pair"][P]], {k: f"{x:.1e}" for k, x in R["fried"].items() if k.startswith(P)})
        print("ablation", {k: {c: round(x[0], 3) for c, x in z.items()} for k, z in R["abl"][P].items()})
        for c in ("E", "cpu", "wall_s"):
            if c == "E" and P == "vm": continue
            g = lambda z: R["abl"][P][z][c][0]
            o = [g("C++ -O0|"+w)/R["main"][P][w]["C++"][c][0] for w in W]; x = [g("Java -Xint|"+w)/R["main"][P][w]["Java"][c][0] for w in W]; print(c, "O0/O2", np.round(o, 2), round(gm(o), 2), "Xint/JIT", np.round(x, 2), round(gm(x), 2))
        for w in R["scal"][P]:
            for i in range(5):
                s = {l: R["scal"][P][w][l][i] for l in L}; print(w, s["C++"]["n"], {c: [round(s[l][c][0], 4) for l in L]+["ratios"]+[round(s[l][c][0]/s["C++"][c][0], 1) if s["C++"][c][0] else None for l in L[1:]] for c in (("E","cpu") if P == "mac" else ("cpu",))})
    for k, x in R["ratio"].items(): print(k, np.round(x, 2))
    print(json.dumps(R["steady"], default=float)); print(R["zero"])
