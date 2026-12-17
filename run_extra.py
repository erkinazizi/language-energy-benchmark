#!/usr/bin/env python3
"""Long runs (one kernel repeated inside one process) and NumPy. Writes extra_data.csv."""
import csv, os, random, subprocess, sys, time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for k in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS"): os.environ.pop(k, None)
J = [("nbody", 1000000, 40), ("matmul", 500, 80), ("sieve", 40000000, 20), ("quicksort", 2000000, 20), ("hashmap", 8000000, 15)]
C = {"C++": ["build/bench_repeat"], "Java": ["java", "-cp", "build", "BenchRepeat"]}
NP = "build/venv/bin/python"; has_np = subprocess.run([NP, "-c", "import numpy"], capture_output=True).returncode == 0 if os.path.exists(NP) else False
jobs = [(r, l, w, n, k) for r in range(6) for w, n, k in J for l in C]     # round 0 = warm-up
if has_np: jobs += [(r, "Python+NumPy", "matmul_numpy", 500, 1) for r in range(6) for _ in range(5)]
random.seed(20261217); jobs.sort(key=lambda j: (j[0], random.random()))
with open("extra_data.csv", "w", newline="") as fh:
    o = csv.writer(fh); o.writerow("round,config,workload,size,repeats,wall_s,user_s,sys_s,maxrss_bytes,energy_J,output".split(","))
    for i, (r, l, w, n, k) in enumerate(jobs):
        cmd = [NP, "python/bench.py", w, str(n)] if l == "Python+NumPy" else C[l] + [w, str(n), str(k)]
        p = subprocess.run(["build/runner", "build/out.txt"] + cmd, capture_output=True, text=True)
        out = set(open("build/out.txt").read().split("\n")) - {""}
        if p.returncode or len(out) != 1: sys.exit("FAILED %s %s %s" % (l, w, p.stderr))
        o.writerow([r, l, w, n, k] + p.stdout.split() + [out.pop()]); fh.flush()
        print("\rextra %d/%d" % (i + 1, len(jobs)), end="", flush=True); time.sleep(0.5)
print("\nNumPy:", "included" if has_np else "not available, skipped")
