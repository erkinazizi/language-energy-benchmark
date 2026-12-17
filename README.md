# Energy Consumption of Python, Java, and C++: A Controlled Experimental Comparison

[![Languages](https://img.shields.io/badge/Languages-C%2B%2B17%20%7C%20Java%20%7C%20Python%203-0071E3?style=flat-square)](#benchmark-workloads)
[![Primary Platform](https://img.shields.io/badge/Primary-Apple%20M2%20(macOS%20Energy%20Counter)-1D1D1F?style=flat-square)](#hardware--software-environments)
[![Replication Platform](https://img.shields.io/badge/Replication-Intel%20Xeon%20VM%20(Linux%20CPU%20Time)-F28C00?style=flat-square)](#hardware--software-environments)
[![Design](https://img.shields.io/badge/Design-Randomized%20Complete--Block%20(n%3D30)-34C759?style=flat-square)](#experimental-methodology)
[![Reproducible](https://img.shields.io/badge/Artifact-Fully%20Reproducible-5856D6?style=flat-square)](#reproducing-results--running-benchmarks)

Official replication package, benchmark suite, raw datasets, and statistical analysis pipeline accompanying the research paper:

> **Energy Consumption of Python, Java, and C++: A Controlled Experimental Comparison**  
> **Sajjad Azizi** — *Master's Student in Artificial Intelligence, Istanbul Atlas University*  
> Course: *Scientific Research Methods and Publication Ethics* (Prof. Dr. Zafer Utlu)

---

## Table of Contents

- [Overview](#overview)
- [Key Findings](#key-findings)
- [Visual Summary](#visual-summary)
- [Quantitative Results](#quantitative-results)
- [Benchmark Workloads](#benchmark-workloads)
- [Experimental Methodology](#experimental-methodology)
- [Hardware & Software Environments](#hardware--software-environments)
- [Repository Structure](#repository-structure)
- [Reproducing Results & Running Benchmarks](#reproducing-results--running-benchmarks)
- [Data Schema & Measurement Caveats](#data-schema--measurement-caveats)
- [Limitations & Threats to Validity](#limitations--threats-to-validity)
- [Citation](#citation)
- [Author](#author)

---

## Overview

Programming language selection has a direct, measurable impact on software energy efficiency and carbon footprint, yet many published comparisons suffer from mismatched algorithms, unverified outputs, missing runtime ablations, or unvalidated energy counters.

This repository provides a **controlled, algorithm-matched, randomized complete-block experiment** comparing **C++17**, **Java (HotSpot JVM)**, and **Python 3 (CPython)** across five distinct computational kernels (`nbody`, `matmul`, `sieve`, `quicksort`, `hashmap`) plus an empty-process baseline. Every run across all languages executes the **exact same algorithm, deterministic PRNG sequence, and input size**, with automated output checksum verification on every single invocation.

The package includes:
- **Primary energy session** on **Apple Silicon (Mac mini M2)** measuring per-process CPU energy directly via the macOS kernel `proc_pid_rusage` (`ri_energy_nj`) counter (**918** total runs; **900** analyzed after warm-up).
- **Cross-architecture replication session** on an **Intel Xeon KVM Linux VM** measuring CPU time, wall time, memory, and C-backed NumPy delegation (**928** total runs; **910** analyzed after warm-up).
- **Targeted counter validation study (`check_cpp.sh`)** executing repeated multi-second C++ runs on Apple M2 to bound short-process energy counter underestimation (**30** runs across 5 workloads).
- **End-to-end analysis and plotting scripts** (`analyze.py`, `figures.py`) that reproduce every metric, confidence interval, hypothesis test, and publication figure directly from `data/`.

---

## Key Findings

1. **Consistent Language Hierarchy (C++ < Java < Python):**  
   Across all five workloads on Apple M2, C++ (`-O2`) consumed the least energy and CPython consumed the most (`p < 0.001` across all Friedman and Holm–Bonferroni-adjusted Wilcoxon tests).
   - **Single-process measured energy (geometric mean vs. C++):** Java consumes **3.35×** and Python consumes **100.6×** the energy of C++ (Python vs. Java: **30.0×**).
   - **Counter-validated long-run C++ baseline (`check_cpp.csv`):** Accounting for short-process counter attenuation in sub-100 ms C++ runs, Java consumes **2.45×** and Python consumes **73.4×** the energy of C++.
   - **Steady-power sensitivity bound:** Multiplying each language's CPU time by its sustained steady-state power gives **2.43×** (Java) and **56.1×** (Python).
   - **Bottom line:** On Apple M2, Java requires roughly **2.4×–3.4×** the energy of optimized C++, while pure Python requires roughly **56×–101×** (**73×–101×** against directly measured long-run C++).

2. **Input-Size Scaling Reverses Short-Run JVM Penalties:**  
   Because the JVM pays a fixed startup and JIT compilation overhead (~`43 ms` CPU time / `0.060 J` for an empty run vs. `2.5 ms` / `0.0008 J` for C++), Java appears slow on tiny inputs but converges rapidly toward C++ as problem size grows by 100×:
   - **N-body (`10⁴ → 10⁶` steps):** Java/C++ CPU-time ratio drops from **22.5× → 2.3×** on Apple M2 (**33.9× → 3.4×** on Xeon VM), whereas Python/C++ widens from **29.6× → 113.4×** on M2 (**21.1× → 69.8×** on Xeon VM).
   - **Quicksort (`2×10⁴ → 2×10⁶` elements):** Java/C++ drops from **10.8× → 1.5×** on M2 (**15.7× → 1.5×** on Xeon VM), while Python/C++ rises from **12.3× → 28.7×** on M2.

3. **Compiler and Runtime Configuration Rival Language Choice:**  
   - Compiling C++ without optimization (`-O0` vs. `-O2`) increases energy consumption by **8.68×** (geometric mean; up to **24.6×** on matrix multiplication), making unoptimized C++ consume **more energy than JIT-compiled Java on 4 of 5 workloads**.
   - Disabling Java's JIT compiler (`-Xint` vs. default HotSpot JIT) increases Java energy by **8.24×** (geometric mean; up to **10.7×** on matrix multiplication), and even makes interpreted Java consume more energy than CPython on `hashmap` (`16.40 J` vs. `8.73 J`).
   - Offloading dense linear algebra (`matmul`) from pure Python loops to C-backed **NumPy** on the Xeon VM reduces Python CPU time by **95.9%** (`4.78 s → 0.195 s`, a **24.5×** speedup), matching JIT-compiled Java (`0.189 s`).

4. **Sub-50 ms Energy Counter Attenuation on macOS:**  
   Plotting mean power (`energy_J / cpu_s`) against process CPU time reveals that Apple's per-process `ri_energy_nj` counter systematically under-reports or returns zero (`-1`) for processes shorter than **~0.05 s**. Running optimized C++ inside a single multi-second loop (`check_cpp.sh`) confirms `8%–116%` higher per-iteration measured energy (largest on `matmul`, which runs in `33 ms` singly), underscoring why raw counter readings on fast compiled binaries must always be audited.

---

## Visual Summary

All five figures are generated directly from `data/` via `python3 analyze.py && python3 figures.py`:

### Figure 1 — Energy per Run Across All Five Workloads (Apple M2)
![Energy per run across workloads on Apple M2](figures/fig1_energy.png)
*Mean CPU energy per run (Joules, log scale) with 95% t-confidence intervals across `n = 30` randomized blocks on Apple M2.*

### Figure 2 — Relative Energy vs. Relative CPU Time (C++ = 1×)
![Relative energy and CPU time ratios compared to C++](figures/fig2_ratio.png)
*Hollow markers show CPU-time ratios relative to C++; solid markers show measured energy ratios with 95% bootstrap confidence intervals (`10,000` resamples). The horizontal gap between CPU-time and energy ratios reflects both average power differences and short-run counter attenuation for fast C++ runs.*

### Figure 3 — Input-Size Scaling Across Both Platforms (Apple M2 & Xeon VM)
![CPU time scaling relative to C++ across input sizes](figures/fig3_scaling.png)
*CPU time relative to C++ across 5 problem scales (`1%`, `3%`, `10%`, `30%`, `100%` of baseline size) for N-body and Quicksort. Solid lines: Apple M2; dashed lines: Intel Xeon VM. Java amortizes JVM startup/JIT overhead as `n` grows; Python's interpreter overhead dominates at scale.*

### Figure 4 — Impact of Compiler & Runtime Configuration (Ablation Study)
![Compiler and runtime ablation on Apple M2](figures/fig4_settings.png)
*Energy per run on Apple M2 comparing `C++ -O2`, `C++ -O0`, `Java JIT`, `Java -Xint` (interpreter only), and `CPython`. Turning off `-O2` in C++ or JIT in Java shifts energy consumption by nearly an order of magnitude.*

### Figure 5 — Per-Process Energy Counter Behavior vs. Execution Duration
![Mean power vs process CPU time on Apple M2](figures/fig5_counter.png)
*Observed mean power (`energy_J / cpu_s`) plotted against process CPU time across all non-build Apple M2 runs. Below `0.05 s` (shaded), `ri_energy_nj` exhibits severe quantization and under-reporting, motivating the long-run C++ validation check (`check_cpp.sh`).*

---

## Quantitative Results

### 1. Primary Session — Apple M2 (`data/mac_raw_data.csv`, `n = 30` blocks)

| Workload | Metric | C++ (`-O2`) | Java (JIT) | Python (CPython) |
| :--- | :--- | :---: | :---: | :---: |
| **N-body** (`1,000,000` steps) | Energy (J) | `0.156 ± 0.006` | `0.536 ± 0.020` | `36.78 ± 0.05` |
| | CPU Time (s) / Peak RSS | `0.062 s` / `1.7 MB` | `0.145 s` / `47.4 MB` | `7.077 s` / `10.0 MB` |
| **Matrix mult.** (`500 × 500`) | Energy (J) | `0.075 ± 0.007` | `0.621 ± 0.009` | `41.19 ± 0.02` |
| | CPU Time (s) / Peak RSS | `0.033 s` / `7.9 MB` | `0.146 s` / `50.4 MB` | `7.465 s` / `40.4 MB` |
| **Sieve** (`40,000,000`) | Energy (J) | `0.261 ± 0.007` | `0.514 ± 0.007` | `18.05 ± 0.02` |
| | CPU Time (s) / Peak RSS | `0.140 s` / `41.7 MB` | `0.198 s` / `83.6 MB` | `3.486 s` / `50.0 MB` |
| **Quicksort** (`2,000,000`) | Energy (J) | `0.404 ± 0.003` | `0.703 ± 0.011` | `21.04 ± 0.02` |
| | CPU Time (s) / Peak RSS | `0.153 s` / `17.7 MB` | `0.223 s` / `60.0 MB` | `4.399 s` / `91.2 MB` |
| **Hash map** (`8,000,000` ops) | Energy (J) | `0.395 ± 0.007` | `1.716 ± 0.035` | `8.73 ± 0.03` |
| | CPU Time (s) / Peak RSS | `0.207 s` / `40.7 MB` | `0.571 s` / `157.1 MB` | `2.440 s` / `119.7 MB` |
| **Empty baseline** (`0`) | Energy (J) | `0.0008 ± 0.0003` | `0.0597 ± 0.0063` | `0.0111 ± 0.0012` |
| | CPU Time (s) / Peak RSS | `0.0025 s` / `1.7 MB` | `0.0430 s` / `41.5 MB` | `0.0232 s` / `10.0 MB` |

### 2. Relative Ratios Across Measurement Methods & Platforms (Relative to C++ = 1×)

| Comparison Method | Comparison | N-body | Matrix mult. | Sieve | Quicksort | Hash map | **Geomean** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Apple M2 — Single-Run Energy** | Java / C++ | `3.43×` | `8.26×` | `1.97×` | `1.74×` | `4.35×` | **`3.35×`** |
| **Apple M2 — Single-Run Energy** | Python / C++ | `235.3×` | `547.8×` | `69.2×` | `52.1×` | `22.1×` | **`100.6×`** |
| **Apple M2 — Long-Run C++ Check** (`check_cpp.csv`) | Java / C++ | `2.30×` | `3.81×` | `1.60×` | `1.61×` | `3.88×` | **`2.45×`** |
| **Apple M2 — Long-Run C++ Check** (`check_cpp.csv`) | Python / C++ | `157.9×` | `253.1×` | `56.0×` | `48.2×` | `19.7×` | **`73.4×`** |
| **Apple M2 — Steady-Power Model** | Java / C++ | `2.79×` | `3.99×` | `1.66×` | `1.28×` | `3.54×` | **`2.43×`** |
| **Apple M2 — Steady-Power Model** | Python / C++ | `161.8×` | `235.6×` | `33.0×` | `29.6×` | `14.9×` | **`56.1×`** |
| **Apple M2 — CPU Time** | Java / C++ | `2.32×` | `4.45×` | `1.42×` | `1.45×` | `2.75×` | **`2.26×`** |
| **Apple M2 — CPU Time** | Python / C++ | `113.4×` | `227.4×` | `24.9×` | `28.7×` | `11.8×` | **`46.5×`** |
| **Xeon VM — CPU Time Replication** | Java / C++ | `3.38×` | `2.79×` | `1.02×` | `1.46×` | `1.93×` | **`1.93×`** |
| **Xeon VM — CPU Time Replication** | Python / C++ | `69.8×` | `70.3×` | `8.99×` | `28.1×` | `6.82×` | **`24.3×`** |

### 3. Compiler & Runtime Ablation (`n = 10` blocks)

| Ablation | Platform / Metric | N-body | Matrix mult. | Sieve | Quicksort | Hash map | **Geomean** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`C++ -O0` / `C++ -O2`** | Apple M2 Energy | `3.24×` | `24.59×` | `9.64×` | `7.87×` | `8.14×` | **`8.68×`** |
| **`Java -Xint` / `Java JIT`** | Apple M2 Energy | `9.93×` | `10.72×` | `8.08×` | `4.63×` | `9.56×` | **`8.24×`** |
| **`Python+NumPy` vs. Pure Python** | Xeon VM CPU Time | — | `0.195 s` vs. `4.777 s` (`-95.9%`) | — | — | — | **`24.5×` faster** |

---

## Benchmark Workloads

Each kernel is implemented identically in [`cpp/bench.cpp`](cpp/bench.cpp), [`java/Bench.java`](java/Bench.java), and [`python/bench.py`](python/bench.py) using a deterministic Lehmer (MINSTD) generator (`s = (s * 48271) % 2147483647`, seed `42`). C++ is compiled with `-ffp-contract=off` to prevent fused multiply-add divergence and guarantee bit-consistent numerical outputs.

| Workload | Default Size (`n`) | Computational Profile | Verified Output Checksum |
| :--- | :---: | :--- | :--- |
| **`nbody`** | `1,000,000` | 5-body solar system gravitational simulation (`dt = 0.01`); tight `double` FP arithmetic & `sqrt` | `-0.169086185` |
| **`matmul`** | `500` | Dense `500 × 500` matrix multiplication (`i-k-j` cache-friendly loop order); nested FP loops & memory streaming | `305697874877` |
| **`sieve`** | `40,000,000` | Sieve of Eratosthenes over a dense byte array; integer indexing & L2/L3/DRAM bandwidth | `2433654 47088408550139` |
| **`quicksort`** | `2,000,000` | Explicit-stack iterative Quicksort (midpoint pivot) on 64-bit integers; branch-heavy & data-dependent access | `1189713175` |
| **`hashmap`** | `8,000,000` | Frequency counting (`8M` lookups/updates across `800k` keys); heap allocation, boxing/hashing, pointer chasing | `799959 1258462279` |
| **`empty`** | `0` | Process launch, runtime initialization, print `"ok"`, and clean exit; isolates fixed startup cost | `ok` |

---

## Experimental Methodology

### Randomized Complete-Block Design (RCBD)
Orchestrated by [`run_experiment.py`](run_experiment.py) using deterministic RNG seed `20261216`:
- **Warm-up (`block = 0`):** 18 runs (`6 workloads × 3 languages`) executed first to warm caches and OS state, then **discarded** during analysis.
- **Main phase (`blocks 1–30`):** 30 complete randomized blocks (`540` runs: `6 workloads × 3 languages × 30 reps`), eliminating time-ordered thermal drift or background-load confounding.
- **Ablation phase (`blocks 1–10`):** `C++ -O0`, `Java -Xint`, and (where NumPy is installed) `Python+NumPy` (`matmul_numpy`), interleaved inside blocks `1–10`.
- **Scaling phase (`blocks 1–10`):** `nbody` and `quicksort` evaluated at `1%`, `3%`, `10%`, and `30%` of baseline `n` (`240` runs) alongside the `100%` main runs.
- **Build phase (`blocks 1–10`):** 10 standalone compilations of C++ and Java (`20` runs; excluded from paper energy totals due to multi-process compiler spawning).
- **Controls:** `100 ms` sleep between consecutive runs; `JAVA_TOOL_OPTIONS`, `_JAVA_OPTIONS`, and `JDK_JAVA_OPTIONS` stripped from environment; `caffeinate -i` prevents macOS idle sleep; strict output-mismatch assertion halts immediately if any language disagrees on any workload/size.

### Process-Level Instrumentation (`runner.c`)
[`runner.c`](runner.c) wraps each benchmark invocation in a clean child process (`fork` + `execvp`) and captures:
- **Wall-clock time (`wall_s`):** High-resolution `CLOCK_MONOTONIC` timestamps bracketing child lifetime.
- **Per-process CPU energy (`energy_J`):** On macOS, calls `waitid(P_PID, pid, &si, WEXITED | WNOWAIT)` so the kernel retains the exited child's accounting record, reads `proc_pid_rusage(pid, RUSAGE_INFO_V6, &ri)` (`ri.ri_energy_nj / 1e9`), and then reaps the child with `wait4`. Returns `-1` when unavailable (Linux) or when the counter reads `0`.
- **CPU time & peak memory:** `ru_utime` (`user_s`), `ru_stime` (`sys_s`), and `ru_maxrss` normalized to bytes (`maxrss_bytes`; already bytes on macOS, multiplied by `1024` on Linux).

### Statistical Analysis (`analyze.py`)
- Summary statistics per `(platform, workload, config)`: mean, 95% Student-t CI, coefficient of variation (CV%), and median.
- Ratio estimates (`Java/C++`, `Python/C++`, `Python/Java`) and cross-workload geometric means with **10,000-iteration paired bootstrap** 95% CIs (seed `20261216`).
- Non-parametric significance testing: **Friedman test** across languages per workload, followed by pairwise **Wilcoxon signed-rank tests** with **Holm–Bonferroni** family-wise error correction and **Cliff's delta** effect sizes.
- **Steady-power sensitivity check:** Estimates conservative energy ratios using steady-state power derived from long-running configurations (`C++ -O0`, `Java -Xint`, `Python`).

---

## Hardware & Software Environments

Metadata recorded automatically in [`data/mac_environment.json`](data/mac_environment.json) and [`data/vm_environment.json`](data/vm_environment.json):

| Specification | Primary Session (Energy + Time) | Replication Session (CPU Time + NumPy) |
| :--- | :--- | :--- |
| **Machine / CPU** | Apple Mac mini — **Apple M2** (8 cores, `arm64`, 8 GB RAM) | Cloud KVM VM — **Intel Xeon @ 2.30 GHz** (2 vCPUs, `x86_64`) |
| **Operating System** | macOS `27.2.1` (`arm64`) | Ubuntu Linux (`6.18.44`, `glibc 2.39`) |
| **C++ Compiler** | Apple Clang `21.0.0` (`-std=c++17 -O2 -ffp-contract=off`) | GCC `13.3.0` (`-std=c++17 -O2 -ffp-contract=off`) |
| **Java Runtime** | OpenJDK Temurin `25.0.5.1` LTS (HotSpot 64-Bit Server VM) | OpenJDK `21.0.13.1` (HotSpot 64-Bit Server VM) |
| **Python Runtime** | CPython `3.9.6` (NumPy not installed) | CPython `3.13.18` (NumPy `2.5.3`) |
| **Energy Sensor** | macOS kernel `ri_energy_nj` (`proc_pid_rusage`) | Not available in VM (`energy_J = -1`) |
| **Session Window** | `2026-12-16 20:03:34` – `20:22:06` (`+03:00`, ~19 min) | `2026-12-16 18:54:10` – `19:14:02` (`+03:00`, ~20 min) |
| **Total Runs Recorded** | `918` (`900` analyzed) + `30` in `check_cpp.csv` | `928` (`910` analyzed, incl. `10` NumPy runs) |

---

## Repository Structure

```text
energy-benchmark/
├── README.md                  # Project documentation (this file)
├── runner.c                   # Low-overhead C harness (wall/CPU time, RSS, macOS ri_energy_nj)
├── run.sh                     # End-to-end build, counter sanity check, and experiment launcher
├── run_experiment.py          # Randomized complete-block benchmark orchestrator (stdlib Python only)
├── check_cpp.sh               # 2-minute repeated-C++ energy counter validation script
├── check_cpp.csv              # Apple M2 multi-second C++ validation dataset (rounds 0–5)
├── analyze.py                 # Full statistical pipeline -> outputs results.json & console tables
├── figures.py                 # Reproduces Figures 1–5 from results.json -> figures/
├── cpp/
│   ├── bench.cpp              # Five benchmark kernels in C++17
│   └── bench_repeat.cpp       # In-process repeat wrapper for multi-second C++ validation
├── java/
│   └── Bench.java             # Five benchmark kernels in Java
├── python/
│   └── bench.py               # Five benchmark kernels in pure Python (+ optional matmul_numpy)
├── data/
│   ├── mac_raw_data.csv       # Primary Apple M2 dataset (918 rows, per-process energy)
│   ├── mac_environment.json   # Apple M2 hardware, OS, and compiler versions
│   ├── vm_raw_data.csv        # Replication Xeon VM dataset (928 rows, CPU time & NumPy)
│   └── vm_environment.json    # Xeon VM hardware, OS, and compiler versions
└── figures/
    ├── fig1_energy.png        # Energy per run (J, log scale)
    ├── fig2_ratio.png         # Energy vs. CPU-time ratios relative to C++
    ├── fig3_scaling.png       # Input-size scaling (Apple M2 & Xeon VM)
    ├── fig4_settings.png      # Compiler & runtime ablation (-O0, -Xint)
    └── fig5_counter.png       # Mean power vs. CPU duration (counter threshold diagnostic)
```

---

## Reproducing Results & Running Benchmarks

### 1. Reproduce Paper Statistics & Figures from Archived Data

Requires **Python 3** with `numpy`, `scipy`, `pandas`, and `matplotlib`:

```bash
pip install numpy scipy pandas matplotlib
python3 analyze.py
python3 figures.py
```

- `analyze.py` reads `data/mac_raw_data.csv` and `data/vm_raw_data.csv`, prints all summary tables and statistical tests to stdout, and writes `results.json`.
- `figures.py` reads `results.json` (and `data/mac_raw_data.csv` for Figure 5) and regenerates `figures/fig1_energy.png` through `figures/fig5_counter.png` at 200 DPI.

### 2. Re-Run the Full Benchmark Experiment on Your Machine

Requires a **C/C++ compiler** (`clang`/`gcc`), **JDK 21+** (`java` & `javac`), and **Python 3** (no third-party Python packages are needed for data collection).

> **Recommended Measurement Protocol (macOS):** Close background applications, connect AC power, disable Low Power Mode, and leave the machine untouched while the experiment runs (~20–30 minutes).

```bash
bash run.sh
```

This compiles `runner.c`, `cpp/bench.cpp` (`-O2` and `-O0`), and `java/Bench.java`, verifies the macOS per-process energy counter, and writes `raw_data.csv` and `environment.json`.

For a quick smoke test with fewer repetitions, override `REPS`, `ABL`, and `SC`:

```bash
REPS=2 ABL=1 SC=1 bash run.sh
```

### 3. Run the 2-Minute Long-Run C++ Counter Check (macOS)

To verify whether optimized C++ draws higher sustained power over multi-second runs than in sub-100 ms single invocations:

```bash
bash check_cpp.sh
```

This builds `cpp/bench_repeat.cpp` and writes `check_cpp.csv` (`round 0` warm-up + `rounds 1–5`, repeating each kernel `15×–80×` inside one process).

---

## Data Schema & Measurement Caveats

### `data/mac_raw_data.csv` & `data/vm_raw_data.csv`

| Column | Type | Description |
| :--- | :--- | :--- |
| `order` | `int` | Global execution sequence index (`0..897` on Mac, `0..907` on VM; blank for `build` rows) |
| `block` | `int` | Randomized block number (`0` = warm-up, discarded by `analyze.py`; `1..30` = measured blocks) |
| `phase` | `str` | Experiment phase: `main`, `ablation`, `scaling`, or `build` |
| `config` | `str` | Configuration: `C++`, `Java`, `Python`, `C++ -O0`, `Java -Xint`, or `Python+NumPy` |
| `workload` | `str` | Kernel name: `nbody`, `matmul`, `matmul_numpy`, `sieve`, `quicksort`, `hashmap`, `empty`, or `compile` |
| `size` | `int` | Problem size parameter `n` (`0` for `empty` and `compile`) |
| `wall_s` | `float` | Monotonic wall-clock duration (seconds) |
| `user_s` | `float` | User-mode CPU time from `wait4` `rusage` (seconds) |
| `sys_s` | `float` | Kernel-mode CPU time from `wait4` `rusage` (seconds) |
| `maxrss_bytes` | `int` | Maximum resident set size normalized to bytes |
| `energy_J` | `float` | Process CPU energy in Joules (`-1.0` if counter returned `0` or is unavailable on the OS) |
| `output` | `str` | Printed kernel checksum verified for exact cross-language equality |

### Important Caveats
- **`energy_J == -1.0`:** Indicates either a platform without `proc_pid_rusage` energy counters (all Xeon VM rows) or a very short macOS process where the kernel counter returned `0` (observed on `4/30` C++ `empty` runs and `5/30` smallest C++ scaling runs).
- **`phase == "build"` rows:** `runner.c` measures only the direct child PID (`c++` / `javac`). Because the C++ compiler driver spawns separate child processes (`clang`/`ld`), `build` rows under-report C++ compilation energy (`0.043 J`) and are **excluded** from the paper's analysis.

---

## Limitations & Threats to Validity

In accordance with open-science and publication-ethics best practices, the following methodological limitations are explicitly documented:

1. **Software-Reported Energy Counter (No External Power Meter):** Energy measurements rely on macOS's on-chip `ri_energy_nj` CPU energy counter rather than an external wall-plug or inline hardware power analyzer (e.g., Monsoon/WattsUp). System-wide DRAM, display, and power-supply conversion losses are excluded.
2. **Short-Duration Counter Attenuation (`< 0.05 s`):** As shown in Figure 5 and verified via `check_cpp.sh`, processes shorter than ~50 ms exhibit downward bias in `ri_energy_nj`. Reporting both single-process ratios (`3.35×` / `100.6×`) and multi-second C++ / steady-power bounds (`2.43×–2.45×` / `56.1×–73.4×`) explicitly brackets this measurement uncertainty.
3. **Post-Hoc Validation Design:** The repeated-C++ check (`check_cpp.sh`) was designed after observing the short-run power drop in the primary M2 session rather than pre-registered prior to data collection.
4. **Single-Threaded Algorithmic Kernels:** All five workloads are single-threaded, CPU- and memory-bound algorithms. Results do not directly generalize to I/O-bound web services, GPU-accelerated ML pipelines, or multi-threaded workloads.
5. **Single Energy-Instrumented Architecture in This Dataset:** Energy is directly measured on Apple M2 (`arm64`), while the Intel Xeon Linux VM replicates CPU time and NumPy scaling without hardware RAPL energy access.

---

## Citation

If you use this benchmark suite, harness, or dataset in your research, please cite:

```bibtex
@unpublished{azizi2026energy,
  author = {Azizi, Sajjad},
  title  = {Energy Consumption of Python, Java, and C++: A Controlled Experimental Comparison},
  note   = {Graduate Research Paper, Scientific Research Methods and Publication Ethics, Istanbul Atlas University},
  year   = {2026}
}
```

---

## Author

**Sajjad Azizi**  
Master's Student in Artificial Intelligence  
Istanbul Atlas University  

*Prepared for the graduate course **Scientific Research Methods and Publication Ethics** (Prof. Dr. Zafer Utlu).*
