# Mini-Courier Planner

Capstone project for **Design & Analysis of Algorithms (ETCCDA302)** - K.R. Mangalam University, Gurugram.

Given a list of parcels and a road network, the planner

1. **sorts** parcels by delivery deadline (merge sort - stable, O(n log n)),
2. **packs** the van with the most valuable set of parcels (0/1 knapsack, dynamic programming),
3. finds shortest road distances with **Dijkstra's algorithm**, and
4. builds the delivery tour with the **nearest-neighbour TSP approximation**
   (optional 2-opt improvement used in the optimisation phase),
5. benchmarks every step on small and large datasets.

## Project structure

```
mini_courier_planner/
├── main.py                 # demo on the sample dataset (Phases 2 & 3)
├── run_benchmarks.py       # Phase 4: runtime tests, charts, correctness evidence
├── scripts_make_screenshots.py
├── courier/
│   ├── models.py           # Parcel dataclass + priority key
│   ├── sorting.py          # merge sort, quick sort, insertion sort
│   ├── knapsack.py         # DP knapsack (+ greedy and brute force for checking)
│   ├── graph.py            # Graph class + Dijkstra + path reconstruction
│   ├── tsp.py              # distance matrix, nearest neighbour, 2-opt, brute force
│   ├── pipeline.py         # integrates all steps, per-step timing, delivery schedule
│   ├── benchmark.py        # runtime experiments and chart generation
│   ├── data_gen.py         # random dataset generators
│   ├── data_io.py          # CSV / JSON loading
│   └── visualize.py        # route map
├── data/                   # sample_parcels.csv, sample_graph.json
├── tests/test_algorithms.py
├── outputs/                # traces, CSVs, charts, route map, screenshots
└── docs/                   # report PDF and screenshots
```

## How to run

Requires Python 3.9+.

```bash
git clone https://github.com/<your-username>/mini-courier-planner.git
cd mini-courier-planner
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python main.py                 # sample run: sorted list, DP table, route, schedule
python main.py --capacity 25   # try a different van capacity (kg)
python run_benchmarks.py       # runtime tables + charts in outputs/
python -m unittest discover -s tests -v   # 12 correctness tests
```

## Input formats

`data/sample_parcels.csv` - columns `pid,destination,weight,value,deadline`
(destination = node id, weight in kg, value = priority score, deadline in hours).

`data/sample_graph.json` - `{"nodes": [{"id","name","x","y"}], "edges": [[u, v, km], ...]}`.
Node `0` is the depot. Distances are illustrative, not real map data.

## Complexity summary

| Step | Algorithm | Time | Space |
|------|-----------|------|-------|
| Prioritise parcels | Merge sort | O(n log n) | O(n) |
| Packing plan | 0/1 knapsack DP | O(nW) | O(nW) |
| Shortest paths | Dijkstra (binary heap) | O((V+E) log V) per source | O(V) |
| Distance matrix | k Dijkstra runs | O(k (V+E) log V) | O(k^2) |
| Route | Nearest neighbour | O(k^2) | O(k) |
| Route (optional) | 2-opt | O(k^2) per pass | O(k) |

## Author

<Your Name> - <Roll No.> - B.Tech CSE - Faculty: Dr. Shweta Agarwal
