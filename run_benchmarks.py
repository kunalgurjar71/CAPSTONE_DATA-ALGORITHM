"""Phase 4 - run all performance tests, write CSVs, charts and a correctness report.

Usage:  python run_benchmarks.py
"""
import json
import os

from courier import benchmark as B

OUT = "outputs"


def main():
    os.makedirs(OUT, exist_ok=True)
    print("Running correctness checks ...")
    checks = B.correctness_checks()
    lines = ["CORRECTNESS EVIDENCE", "=" * 60]
    for desc, ok in checks:
        lines.append(f"[{'PASS' if ok else 'FAIL'}] {desc}")
    print("\n".join(lines))
    open(os.path.join(OUT, "correctness_report.txt"), "w").write("\n".join(lines) + "\n")

    print("Benchmarking sorting ...");   sorting = B.bench_sorting()
    print("Benchmarking knapsack ...");  kn_n, kn_w = B.bench_knapsack()
    print("Benchmarking Dijkstra ...");  dij = B.bench_dijkstra()
    print("Benchmarking TSP ...");       tsp = B.bench_tsp()
    print("Benchmarking full pipeline ..."); pipe = B.bench_pipeline()

    B.save_csv(sorting, f"{OUT}/bench_sorting.csv")
    B.save_csv(kn_n, f"{OUT}/bench_knapsack_vs_n.csv")
    B.save_csv(kn_w, f"{OUT}/bench_knapsack_vs_capacity.csv")
    B.save_csv(dij, f"{OUT}/bench_dijkstra.csv")
    B.save_csv(tsp, f"{OUT}/bench_tsp.csv")
    B.save_csv(pipe, f"{OUT}/bench_pipeline.csv")
    json.dump({"sorting": sorting, "knapsack_n": kn_n, "knapsack_w": kn_w, "dijkstra": dij,
               "tsp": tsp, "pipeline": pipe}, open(f"{OUT}/bench_all.json", "w"), indent=1)
    paths = B.make_charts(sorting, kn_n, kn_w, dij, tsp, pipe, OUT)
    print("Charts written:", ", ".join(paths.values()))

    print("\nSORTING (ms):")
    for r in sorting:
        print(" n=%-5d" % r["n"], {k: (round(v * 1000, 2) if v is not None else None)
                                   for k, v in r.items() if k != "n"})
    print("PIPELINE (ms):")
    for r in pipe:
        print(" ", {k: (round(v * 1000, 2) if k in ("sorting", "knapsack", "dijkstra",
                                                     "nearest_neighbor", "two_opt") else round(v, 1) if isinstance(v, float) else v)
                    for k, v in r.items()})


if __name__ == "__main__":
    main()
