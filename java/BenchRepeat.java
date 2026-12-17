// Repeats one kernel inside a single process: java BenchRepeat <workload> <size> <repeats>
public class BenchRepeat {
  public static void main(String[] v) { for (int i = 0; i < Integer.parseInt(v[2]); i++) Bench.main(v); }
}
