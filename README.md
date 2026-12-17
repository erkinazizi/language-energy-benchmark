# Energy benchmark: C++, Java, Python

Supplementary material for "Energy Consumption of Python, Java, and C++: A Controlled Experimental Comparison".

| File | Purpose |
| --- | --- |
| `cpp/`, `java/`, `python/` | The same five algorithms in three languages |
| `runner.c` | Starts one process; records time, CPU time, memory, and (on macOS) processor energy |
| `run_all.sh` | Builds everything, runs all measurements, packs one result file |
| `run_experiment.py` | The randomised block experiment |
| `run_extra.py` | Long runs of C++ and Java, and NumPy |
| `data/` | Raw data of both sessions: Apple M2 (energy) and Xeon virtual machine (CPU time) |
| `analyze.py`, `figures.py` | Reproduce all numbers and figures of the paper from `data/` |

Analysis: `python3 analyze.py && python3 figures.py` (needs numpy, scipy, pandas, matplotlib).

In `energy_J`, -1 means that the counter returned zero or was not available. The compile rows do not measure
C++ energy correctly, because the compiler starts child processes; they are not used in the paper.
# language-energy-benchmark
