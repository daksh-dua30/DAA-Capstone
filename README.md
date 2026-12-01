# Mini-Courier Planner (DAA Capstone Assignment)

An individual Python prototype implementing an intelligent courier planning pipeline combining Merge Sort, 0/1 Knapsack Dynamic Programming, Dijkstra's shortest-path algorithm, and Nearest-Neighbor tour approximation.

## Project Structure

```text
mini_courier_planner/
├── charts/
│   └── runtime_comparison.png
├── datasets/
│   ├── small_dataset.json
│   └── large_dataset.json
├── outputs/
│   └── sample_execution_output.txt
├── benchmark.py
├── graph_routing.py
├── knapsack.py
├── main.py
├── models.py
├── sorting.py
└── README.md
```

## Modules & Algorithmic Overview

- **Phase 1 — Data Models & Pipeline (`models.py`, `main.py`):** Defines `Parcel`, `TripPlan`, and the weighted adjacency-list `Graph` representation, orchestrating parcel sorting, trip packing, shortest paths, and tour generation.
- **Phase 2 — Package Prioritization & Box Filling (`sorting.py`, `knapsack.py`):**
  - **Merge Sort (`merge_sort_parcels`):** Orders parcels by `(deadline_hour ASC, priority DESC)` in $O(n \log n)$ time and $O(n)$ auxiliary space.
  - **0/1 Knapsack DP (`knapsack_pack_parcels`):** Selects the highest-priority parcel subset within integer `trip_capacity` in $O(n \cdot W)$ time and $O(n \cdot W)$ auxiliary space, with backtracking to reconstruct selected items and `format_dp_table` to display the DP table on small inputs.
- **Phase 3 — Route Maker & Graph Processing (`graph_routing.py`):**
  - **Dijkstra's Algorithm (`dijkstra_shortest_paths`, `reconstruct_path`):** Computes shortest paths and distances from the depot using a binary min-heap in $O((V + E) \log V)$ time and $O(V + E)$ worst-case auxiliary space ($O(V)$ distance/parent maps plus up to $O(E)$ heap entries).
  - **Nearest-Neighbor Tour (`nearest_neighbor_tour`):** Greedily visits unvisited delivery stops using Dijkstra shortest-path distances, optionally returning to the depot.
- **Phase 4 — Performance Testing & Optimization (`benchmark.py`):** Benchmarks across small and larger synthetic problem sizes using `time.perf_counter()` and saves the scaling chart to `charts/runtime_comparison.png`.
- **Phase 5 — Execution Trace & Submission (`outputs/sample_execution_output.txt`):** Stores sample pipeline output alongside datasets and charts for reporting, demonstration, and viva.

## Setup & Execution

```bash
pip install matplotlib
python main.py --dataset small --save-sample
python main.py --dataset large --generate-large
python benchmark.py
```

## Optimization Notes (Phase 4)

- **Precomputing shortest paths:** Running Dijkstra inside every Nearest-Neighbor step repeats work when stops repeat; precomputing distances across unique stops reduces redundant heap searches.
- **DP memory trade-off:** A 1D rolling DP table can lower space from $O(n \cdot W)$ to $O(W)$ when item backtracking is not required.
- **Tour refinement:** Adding a **2-opt** local improvement pass after Nearest-Neighbor can shorten routes on larger stop sets.
