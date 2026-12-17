#!/usr/bin/env python3
"""Figures 1-5 from results.json."""
import json, numpy as np, matplotlib, os; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = json.load(open("results.json")); L = ["C++","Java","Python"]; W = ["nbody","matmul","sieve","quicksort","hashmap"]
N = {"nbody":"N-body","matmul":"Matrix mult.","sieve":"Sieve","quicksort":"Quicksort","hashmap":"Hash map"}
C = {"C++":"#0071E3","Java":"#F28C00","Python":"#3A3A3C"}; MK = {"C++":"o","Java":"s","Python":"^"}
plt.rcParams.update({"font.family":["Liberation Sans","Arial","DejaVu Sans"],"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#86868B",
  "axes.labelcolor":"#1D1D1F","xtick.color":"#1D1D1F","ytick.color":"#1D1D1F","axes.grid":True,"grid.color":"#E5E5EA","axes.axisbelow":True,"legend.frameon":False,"savefig.dpi":200})
os.makedirs("figures", exist_ok=True)
def save(f, n): f.tight_layout(); f.savefig(f"figures/{n}.png"); plt.close(f)
num = lambda x: f"{x:.2f}" if x < 10 else f"{x:.1f}"
M = R["main"]["mac"]; A = R["abl"]["mac"]; x = np.arange(5)
f, a = plt.subplots(figsize=(8,4.3))
for i, l in enumerate(L):
    e = [M[w][l]["E"][0] for w in W]; c = [M[w][l]["E"][1] for w in W]
    a.bar(x+(i-1)*.27, e, .25, yerr=c, color=C[l], label=l, capsize=3, error_kw=dict(lw=1, ecolor="#6E6E73"))
    for j in range(5): a.text(x[j]+(i-1)*.27, (e[j]+c[j])*1.09, num(e[j]), ha="center", fontsize=8.5)
a.set_yscale("log"); a.set_ylim(.03,200); a.set_xticks(x,[N[w] for w in W]); a.set_ylabel("Energy per run (J), log scale"); a.grid(axis="x",visible=False); a.legend(ncol=3,loc="upper left"); save(f,"fig1_energy")
f, a = plt.subplots(figsize=(8,4.1)); K = W+["geomean"]
for l, dy in (("Java",.17),("Python",-.17)):
    for i, w in enumerate(K):
        y = 5-i+dy; m, lo, hi = R["ratio"][f"mac|E|{l}/C++|{w}"]; t = R["ratio"][f"mac|cpu|{l}/C++|{w}"][0]
        a.plot([t,m],[y,y],color=C[l],lw=1.4,alpha=.45,zorder=1); a.plot([lo,hi],[y,y],color=C[l],lw=2.5)
        a.plot(t,y,MK[l],mfc="white",mec=C[l],ms=7,label=f"{l}: CPU time" if i==0 else None); a.plot(m,y,MK[l],color=C[l],ms=7,label=f"{l}: energy" if i==0 else None)
        a.text(max(hi,t)*1.1,y,f"{m:.0f}×" if m>=10 else f"{m:.1f}×",va="center",fontsize=9.5)
a.axvline(1,color=C["C++"],lw=1.5,ls="--"); a.text(1.04,5.62,"C++ = 1",color=C["C++"],fontsize=9.5)
a.set_xscale("log"); a.set_xlim(.85,1300); a.set_xticks([1,2,5,10,20,50,100,200,500],["1","2","5","10","20","50","100","200","500"]); a.minorticks_off()
a.set_yticks(range(6),[*[N[w] for w in W],"Geometric mean"][::-1]); a.set_ylim(-.5,5.95); a.set_xlabel("Relative to C++ (log scale)"); a.grid(axis="y",visible=False); a.legend(loc="lower right",fontsize=9.5); save(f,"fig2_ratio")
f, ax = plt.subplots(1,2,figsize=(8,3.7),sharey=True)
for a, w, xl in zip(ax,("nbody","quicksort"),("N-body: time steps","Quicksort: elements")):
    for P, ls, lab in (("mac","-","Apple M2"),("vm","--","Xeon VM")):
        s = R["scal"][P][w]; n = [q["n"] for q in s["C++"]]
        a.plot(n,[j["cpu"][0]/c["cpu"][0] for j,c in zip(s["Java"],s["C++"])],ls,color=C["Java"],marker=MK["Java"],mfc=C["Java"] if P=="mac" else "white",ms=6,lw=2,label=f"Java, {lab}")
        a.plot(n,[j["cpu"][0]/c["cpu"][0] for j,c in zip(s["Python"],s["C++"])],ls,color=C["Python"],marker=MK["Python"],mfc=C["Python"] if P=="mac" else "white",ms=6,lw=2,label=f"Python, {lab}")
    a.set_xscale("log"); a.set_yscale("log"); a.set_xlabel(xl); a.set_yticks([1,2,5,10,20,50,100],["1","2","5","10","20","50","100"]); a.minorticks_off()
ax[0].set_ylabel("CPU time relative to C++"); ax[0].legend(fontsize=8.5); save(f,"fig3_scaling")
f, a = plt.subplots(figsize=(8,4.2))
S = [("C++ -O2",C["C++"],lambda w:M[w]["C++"]["E"][0]),("C++ -O0","#8EC1F5",lambda w:A["C++ -O0|"+w]["E"][0]),("Java JIT",C["Java"],lambda w:M[w]["Java"]["E"][0]),("Java interpreter only","#FAD199",lambda w:A["Java -Xint|"+w]["E"][0]),("CPython",C["Python"],lambda w:M[w]["Python"]["E"][0])]
for i,(n,c,g) in enumerate(S): a.bar(x+(i-2)*.165,[g(w) for w in W],.15,color=c,label=n)
a.set_yscale("log"); a.set_ylim(.03,300); a.set_xticks(x,[N[w] for w in W]); a.set_ylabel("Energy per run (J), log scale"); a.grid(axis="x",visible=False); a.legend(ncol=3,loc="upper left",fontsize=9.5); save(f,"fig4_settings")
import pandas as pd
d = pd.read_csv("data/mac_raw_data.csv" if os.path.exists("data/mac_raw_data.csv") else "raw_data.csv"); d = d[(d.block>0)&(d.phase!="build")&(d.workload!="empty")]; d["cpu"]=d.user_s+d.sys_s; d["P"]=d.energy_J.clip(lower=0)/d.cpu
f, a = plt.subplots(figsize=(8,3.9)); a.axvspan(.002,.05,color="#F5F5F7",zorder=0)
for l, nm in (("C++","C++"),("Java","Java"),("Python","Python")):
    q = d[d.config.str.startswith(l)]; a.scatter(q.cpu,q.P,s=14,color=C[l],alpha=.45,marker=MK[l],label=nm,linewidths=0)
a.set_xscale("log"); a.set_xlim(.0022,10); a.set_ylim(0,6.5); a.set_xticks([.003,.01,.03,.1,.3,1,3,10],["0.003","0.01","0.03","0.1","0.3","1","3","10"]); a.minorticks_off()
a.text(.0025,6.05,"Below 0.05 s: not reliable",fontsize=9.5,color="#6E6E73"); a.set_xlabel("CPU time of the process (s), log scale"); a.set_ylabel("Mean power while running (W)"); a.legend(loc="lower right",markerscale=1.8); save(f,"fig5_counter")
