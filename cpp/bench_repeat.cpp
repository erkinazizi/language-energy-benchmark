// Repeats one kernel inside a single process: bench_repeat <workload> <size> <repeats>
#define main bench_main
#include "bench.cpp"
#undef main
int main(int c, char** v) { int r = atoi(v[3]); for (int i = 0; i < r; i++) bench_main(c, v); }
