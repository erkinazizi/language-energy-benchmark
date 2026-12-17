#!/usr/bin/env python3
"""Randomised complete-block benchmark of C++, Java and Python.
Writes raw_data.csv (one row per process) and environment.json. No third-party packages needed."""
import csv, json, os, platform, random, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
REPS = int(os.environ.get("REPS", 30)); ABL = int(os.environ.get("ABL", 10)); SC = int(os.environ.get("SC", 10))
for k in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS"): os.environ.pop(k, None)
PY = sys.executable
SIZES = {"nbody": 1000000, "matmul": 500, "sieve": 40000000, "quicksort": 2000000, "hashmap": 8000000}
CMD = {"C++": ["build/bench_O2"], "Java": ["java", "-cp", "build", "Bench"], "Python": [PY, "python/bench.py"],
       "C++ -O0": ["build/bench_O0"], "Java -Xint": ["java", "-Xint", "-cp", "build", "Bench"]}
jobs = []
for r in range(REPS + 1):                       # block 0 = warm-up, discarded in the analysis
    for w, n in list(SIZES.items()) + [("empty", 0)]:
        for l in ("C++", "Java", "Python"): jobs.append((r, "main", l, w, n))
for r in range(1, ABL + 1):
    for w, n in SIZES.items():
        for l in ("C++ -O0", "Java -Xint"): jobs.append((r, "ablation", l, w, n))
    jobs.append((r, "ablation", "Python+NumPy", "matmul_numpy", SIZES["matmul"]))
for r in range(1, SC + 1):
    for w in ("nbody", "quicksort"):
        for f in (0.01, 0.03, 0.1, 0.3):
            for l in ("C++", "Java", "Python"): jobs.append((r, "scaling", l, w, int(SIZES[w] * f)))
random.seed(20261216)
jobs.sort(key=lambda j: (j[0], random.random()))  # random order inside each block
def sh(c):
    p = subprocess.run(c, capture_output=True, text=True); return (p.stdout + p.stderr).strip()
try: import numpy; npv = numpy.__version__
except ImportError: npv = None; jobs = [j for j in jobs if j[3] != "matmul_numpy"]
env = {"platform": platform.platform(), "machine": platform.machine(), "cores": os.cpu_count(), "python": platform.python_version(),
       "numpy": npv, "java": sh(["java", "-version"]), "cxx": sh(["c++", "--version"]).split("\n")[0],
       "cpu": sh(["sysctl", "-n", "machdep.cpu.brand_string"]) if sys.platform == "darwin" else sh(["lscpu"]),
       "start": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "sizes": SIZES, "reps": REPS}
expect = {}; t0 = time.time()
with open("raw_data.csv", "w", newline="") as fh:
    out = csv.writer(fh); out.writerow("order,block,phase,config,workload,size,wall_s,user_s,sys_s,maxrss_bytes,energy_J,output".split(","))
    for i, (r, ph, l, w, n) in enumerate(jobs):
        cmd = CMD.get(l, CMD["Python"])
        p = subprocess.run(["build/runner", "build/out.txt"] + cmd + [w, str(n)], capture_output=True, text=True)
        if p.returncode: sys.exit("FAILED: %s %s\n%s" % (l, w, p.stderr))
        o = open("build/out.txt").read().strip()
        key = ("matmul" if w == "matmul_numpy" else w, n)
        if expect.setdefault(key, o) != o: sys.exit("OUTPUT MISMATCH %s %s: %s != %s" % (l, key, o, expect[key]))
        out.writerow([i, r, ph, l, w, n] + p.stdout.split() + [o]); fh.flush()
        if i % 25 == 0: print("\r%d/%d  %.0f min elapsed" % (i, len(jobs), (time.time() - t0) / 60), end="", flush=True)
        time.sleep(0.1)
    for r in range(1, 11):                      # build cost
        for l, c in (("C++", ["c++", "-std=c++17", "-O2", "-ffp-contract=off", "cpp/bench.cpp", "-o", "build/tmp_bench"]),
                     ("Java", ["javac", "-d", "build/tmp", "java/Bench.java"])):
            p = subprocess.run(["build/runner", "build/out.txt"] + c, capture_output=True, text=True)
            out.writerow(["", r, "build", l, "compile", 0] + p.stdout.split() + [""])
env["end"] = time.strftime("%Y-%m-%dT%H:%M:%S%z"); json.dump(env, open("environment.json", "w"), indent=1)
print("\nDone: %d runs in %.0f min" % (len(jobs), (time.time() - t0) / 60))
