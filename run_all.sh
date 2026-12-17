#!/bin/bash
# bash run_all.sh        full experiment + long runs (about 30 min)
# bash run_all.sh extra  only the long runs and NumPy (about 6 min)
cd "$(dirname "$0")" || exit 1
command -v c++ >/dev/null || { echo "C++ compiler missing. On a Mac run: xcode-select --install"; exit 1; }
java -version >/dev/null 2>&1 && javac -version >/dev/null 2>&1 || { echo "JDK missing. Install Temurin JDK 25 from https://adoptium.net and try again."; exit 1; }
mkdir -p build build/tmp
PY=python3; [ "$(uname)" = Darwin ] && /usr/bin/python3 --version >/dev/null 2>&1 && PY=/usr/bin/python3   # same system Python on every Mac
cc -O2 runner.c -o build/runner && c++ -std=c++17 -O2 -ffp-contract=off cpp/bench.cpp -o build/bench_O2 && \
c++ -std=c++17 -O0 -ffp-contract=off cpp/bench.cpp -o build/bench_O0 && \
c++ -std=c++17 -O2 -ffp-contract=off cpp/bench_repeat.cpp -o build/bench_repeat && javac -d build java/Bench.java java/BenchRepeat.java || exit 1
[ -x build/venv/bin/python ] || { $PY -m venv build/venv && build/venv/bin/python -m pip install -q numpy; } >/dev/null 2>&1
K=""; NAME=$(uname -s)
if [ "$(uname)" = Darwin ]; then
  K="caffeinate -i"; NAME=$(sysctl -n machdep.cpu.brand_string | tr ' ' '_')
  { echo "model: $(sysctl -n hw.model)"; echo "cpu: $(sysctl -n machdep.cpu.brand_string)"; echo "memory_bytes: $(sysctl -n hw.memsize)"
    echo "performance_cores: $(sysctl -n hw.perflevel0.physicalcpu)"; echo "efficiency_cores: $(sysctl -n hw.perflevel1.physicalcpu)"
    echo "macos: $(sw_vers -productVersion)"; pmset -g batt | head -1; pmset -g | grep -i lowpowermode; java -version 2>&1 | head -1; $PY --version; c++ --version | head -1; } > machine.txt 2>&1
  cat machine.txt
  java -version 2>&1 | grep -q '"25' || echo "Note: the M2 run used Java 25. This Mac has another version; JDK 25 is better for the comparison."
  grep -q "Battery Power" machine.txt && { echo ">>> Connect the charger first, then start again."; exit 1; }
  grep -qi "lowpowermode *1" machine.txt && { echo ">>> Turn Low Power Mode off first, then start again."; exit 1; }
  e=$(build/runner build/out.txt $PY python/bench.py nbody 200000 | awk '{print $5}'); echo "Energy counter test: $e J"
  awk "BEGIN{exit !($e>0)}" || { echo ">>> This Mac does not return per-process energy. Please report this message."; exit 1; }
else lscpu > machine.txt; fi
rm -f raw_data.csv environment.json extra_data.csv
if [ "$1" != extra ]; then $K $PY run_experiment.py || exit 1; fi
$K $PY run_extra.py || exit 1
OUT="results_${NAME}.zip"; rm -f "$OUT"
$PY - "$OUT" <<'P'
import os, sys, zipfile
with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as z:
    for f in ("raw_data.csv", "environment.json", "extra_data.csv", "machine.txt"):
        if os.path.exists(f): z.write(f)
P
echo ""; echo "FINISHED. Send this one file: $(pwd)/$OUT"
