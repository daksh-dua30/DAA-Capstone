# Mini-Courier Planner (DAA Capstone Assignment)

An individual Python prototype implementing an intelligent courier planning pipeline combining sorting, dynamic programming, graph shortest paths, and nearest-neighbor route approximation.

## Project Structure

```text
MINI_COURIER_PLANNER/
├── planner.py
├── main.py
├── benchmarks.py
├── README.md
├── data/
│   └── sample_data.json
└── outputs/
    ├── benchmark_results.csv
    └── runtime_comparison.png
```

## Phase-by-Phase Architecture

1. **Phase 1 — Problem Design & Data Modeling:**
   - **Parcel:** `parcel_id`, `destination`, `weight` (integer kg), `priority` (integer importance), `deadline_hour` (integer hours).
   - **Graph:** Weighted directed/undirected adjacency list (`dict[str, list[tuple[str, float]]]`).
   - **Pipeline:** Sort parcels $\rightarrow$ Select optimal subset for one trip via 0/1 Knapsack DP $\rightarrow$ Compute shortest paths via Dijkstra $\rightarrow$ Build delivery sequence via Nearest-Neighbor TSP approximation $\rightarrow$ Benchmark and visualize runtimes.
2. **Phase 2 — Package Prioritization & Box Filling:**
   - **Merge Sort:** Sorts parcels by `(deadline_hour ASC, priority DESC)` in $O(n \log n)$ time and $O(n)$ space.
   - **0/1 Knapsack DP:** Selects parcels maximizing total priority within `trip_capacity` in $O(n \cdot W)$ time and $O(n \cdot W)$ space (with backtracking to recover packed items).
3. **Phase 3 — Route Maker & Graph Processing:**
   - **Dijkstra's Algorithm:** Computes shortest distances and parent paths from a source node using a binary min-heap in $O((V + E) \log V)$ time and $O(V)$ space.
   - **Nearest-Neighbor TSP Heuristic:** Greedily visits the nearest unvisited destination from the current stop using Dijkstra shortest distances, optionally returning to the depot.
4. **Phase 4 — Performance Testing & Optimization:**
   - Benchmarks across small and larger synthetic instances using `time.perf_counter()` and exports `outputs/benchmark_results.csv` and `outputs/runtime_comparison.png`.
   - **Optimization Opportunities:**
     - Precompute shortest-path distance matrices once per unique stop rather than re-running Dijkstra inside every Nearest-Neighbor step.
     - Use a 1D rolling DP array when only maximum priority (without item reconstruction) is needed to reduce space from $O(n \cdot W)$ to $O(W)$.
     - Apply a **2-opt** local search pass after Nearest-Neighbor to reduce tour length on larger stop sets.
5. **Phase 5 — Demonstration & Submission:**
   - Includes sample data, automated correctness checks, runtime charts, and CLI outputs ready for demonstration and viva.

## How to Run

```bash
pip install matplotlib
python main.py
python benchmarks.py
```
