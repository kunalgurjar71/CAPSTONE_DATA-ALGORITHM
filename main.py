"""Mini-Courier Planner - demo on the sample dataset (Phases 2 and 3).

Usage:
    python main.py                      # uses data/sample_*.{csv,json}
    python main.py --capacity 25        # change the van capacity (kg)
"""
import argparse
import json
import os

from courier.data_io import load_graph, load_parcels
from courier.knapsack import knapsack_bruteforce, knapsack_greedy
from courier.pipeline import SERVICE_HOURS, SPEED_KMH, plan_trip
from courier.tsp import brute_force_optimal
from courier.visualize import plot_route_map

DEPOT = 0


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("--parcels", default="data/sample_parcels.csv")
    ap.add_argument("--graph", default="data/sample_graph.json")
    ap.add_argument("--capacity", type=int, default=22, help="van capacity in kg")
    ap.add_argument("--out", default="outputs")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    parcels, graph = load_parcels(args.parcels), load_graph(args.graph)
    res = plan_trip(parcels, graph, DEPOT, args.capacity)
    name = graph.names
    L = []                                   # output trace lines
    out = L.append

    out("=" * 78)
    out("MINI-COURIER PLANNER - OUTPUT TRACE")
    out("=" * 78)
    out(f"Parcels loaded: {len(parcels)}   Graph: {len(graph.nodes)} nodes, "
        f"{graph.num_edges} edges   Van capacity: {args.capacity} kg")

    out("\n--- PHASE 2a: PARCELS SORTED BY DEADLINE (merge sort, ties -> higher value) ---")
    out(f"{'Rank':<5}{'Parcel':<8}{'Dest':<16}{'Wt(kg)':<8}{'Value':<7}{'Deadline(h)'}")
    for i, p in enumerate(res.sorted_parcels, 1):
        out(f"{i:<5}{p.pid:<8}{name[p.destination]:<16}{p.weight:<8}{p.value:<7}{p.deadline:g}")

    out("\n--- PHASE 2b: 0/1 KNAPSACK DP TABLE (rows = parcels in sorted order, cols = capacity) ---")
    cap = args.capacity
    out("      cap " + "".join(f"{c:>4}" for c in range(cap + 1)))
    out("  i  Parcel" + "-" * (4 * (cap + 1) + 1))
    out("  0  (none) " + "".join(f"{v:>4}" for v in res.dp_table[0]))
    for i, p in enumerate(res.sorted_parcels, 1):
        out(f"{i:>3}  {p.pid:<6}  " + "".join(f"{v:>4}" for v in res.dp_table[i]))

    tot_w = sum(p.weight for p in res.chosen)
    out(f"\nOptimal packing value (DP): {res.best_value}")
    out(f"Selected parcels: {', '.join(p.pid for p in res.chosen)}")
    out(f"Total weight: {tot_w} kg of {cap} kg   Total value: {sum(p.value for p in res.chosen)}")
    left = [p.pid for p in res.sorted_parcels if p not in res.chosen]
    out(f"Left for the next trip: {', '.join(left)}")
    gv, _ = knapsack_greedy(res.sorted_parcels, cap)
    bf = knapsack_bruteforce(res.sorted_parcels, cap)
    out(f"Check: brute force optimum = {bf} (matches DP: {bf == res.best_value}); "
        f"greedy-by-ratio value = {gv}")

    out("\n--- PHASE 3a: DIJKSTRA SHORTEST DISTANCES FROM DEPOT ---")
    from courier.graph import dijkstra, reconstruct_path
    dist, prev = dijkstra(graph, DEPOT)
    for s in res.stops:
        path = " -> ".join(name[n] for n in reconstruct_path(prev, DEPOT, s))
        out(f"Depot -> {name[s]:<15} {dist[s]:>6.1f} km   via {path}")

    out("\n--- PHASE 3b: PAIRWISE SHORTEST-DISTANCE MATRIX (km) BETWEEN REQUIRED NODES ---")
    nodes = [DEPOT] + res.stops
    out(" " * 16 + "".join(f"{name[n][:9]:>10}" for n in nodes))
    for u in nodes:
        out(f"{name[u][:15]:<16}" + "".join(f"{res.D[u][v]:>10.1f}" for v in nodes))

    out("\n--- PHASE 3c: NEAREST-NEIGHBOUR TSP ROUTE ---")
    out("Stop order: " + " -> ".join(name[n] for n in res.route))
    out(f"Total route length: {res.route_km:.1f} km")
    out("Full road path (incl. junctions): " + " -> ".join(name[n] for n in res.full_path))
    if len(res.stops) <= 9:
        _, opt = brute_force_optimal(res.D, DEPOT, res.stops)
        out(f"Optimal tour (brute force): {opt:.1f} km   NN/optimal ratio = {res.route_km / opt:.3f}")

    out(f"\n--- DELIVERY SCHEDULE (speed {SPEED_KMH:g} km/h, {SERVICE_HOURS * 60:g} min per stop) ---")
    out(f"{'Parcel':<8}{'Stop':<16}{'ETA(h)':<9}{'Deadline(h)':<13}Status")
    for r in res.schedule:
        out(f"{r['pid']:<8}{name[r['node']]:<16}{r['eta']:<9.2f}{r['deadline']:<13g}"
            f"{'ON TIME' if r['on_time'] else 'LATE'}")
    late = [r["pid"] for r in res.schedule if not r["on_time"]]
    out(f"\nOn-time: {len(res.schedule) - len(late)}/{len(res.schedule)}"
        + (f"   Late: {', '.join(late)}" if late else ""))

    out("\n--- RUNTIME OF EACH STEP (this run) ---")
    for k, v in res.timings.items():
        out(f"{k:<18}{v * 1000:>9.4f} ms")

    text = "\n".join(L)
    print(text)
    with open(os.path.join(args.out, "output_trace.txt"), "w") as f:
        f.write(text + "\n")

    plot_route_map(graph, res.route, res.full_path, res.stops,
                   os.path.join(args.out, "route_map.png"),
                   f"Nearest-neighbour delivery route - {res.route_km:.1f} km")
    summary = {
        "capacity": cap, "best_value": res.best_value,
        "selected": [p.pid for p in res.chosen], "total_weight": tot_w,
        "left": left, "route": [name[n] for n in res.route], "route_km": round(res.route_km, 2),
        "full_path": [name[n] for n in res.full_path],
        "schedule": res.schedule,
        "timings_ms": {k: v * 1000 for k, v in res.timings.items()},
    }
    if len(res.stops) <= 9:
        summary["optimal_km"] = round(opt, 2)
    summary["greedy_value"] = gv
    with open(os.path.join(args.out, "results.json"), "w") as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    main()
