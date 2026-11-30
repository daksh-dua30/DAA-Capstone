from pathlib import Path
import random
import time
from typing import Dict, List

import matplotlib.pyplot as plt

from graph_routing import dijkstra_shortest_paths, nearest_neighbor_tour
from knapsack import knapsack_pack_parcels
from models import Graph, Parcel
from sorting import merge_sort_parcels


BASE_DIR = Path(__file__).parent
CHARTS_DIR = BASE_DIR / "charts"


def random_courier_problem(
    num_nodes: int, num_parcels: int, capacity: int, seed: int
) -> tuple[Graph, List[Parcel]]:
    rng = random.Random(seed)
    nodes = ["Depot"] + [f"N{i}" for i in range(1, num_nodes)]
    graph: Graph = {u: [] for u in nodes}

    for i in range(1, num_nodes):
        u, v = nodes[i - 1], nodes[i]
        w = float(rng.randint(1, 15))
        graph[u].append((v, w))
        graph[v].append((u, w))

    for u in nodes:
        for _ in range(rng.randint(1, 3)):
            v = rng.choice(nodes)
            if v != u and all(nbr != v for nbr, _ in graph[u]):
                w = float(rng.randint(2, 20))
                graph[u].append((v, w))
                graph[v].append((u, w))

    dest_pool = nodes[1:] if len(nodes) > 1 else ["Depot"]
    parcels = [
        Parcel(
            parcel_id=f"P{idx + 1}",
            destination=rng.choice(dest_pool),
            weight=rng.randint(1, max(2, capacity // 3)),
            priority=rng.randint(10, 100),
            deadline_hour=rng.randint(1, 12),
        )
        for idx in range(num_parcels)
    ]
    return graph, parcels


def run_benchmarks(
    configs: List[tuple[int, int, int]], repeats: int = 3, seed: int = 42
) -> List[Dict[str, float]]:
    rows: List[Dict[str, float]] = []

    for idx, (n_nodes, n_parcels, cap) in enumerate(configs):
        sort_t = dp_t = dijkstra_t = tour_t = 0.0

        for r in range(repeats):
            graph, parcels = random_courier_problem(
                n_nodes, n_parcels, cap, seed=seed + idx * 100 + r
            )

            t0 = time.perf_counter()
            sorted_p = merge_sort_parcels(parcels)
            t1 = time.perf_counter()
            _, packed, _ = knapsack_pack_parcels(sorted_p, cap)
            t2 = time.perf_counter()
            _, _ = dijkstra_shortest_paths(graph, "Depot")
            t3 = time.perf_counter()
            stops = [p.destination for p in packed]
            _, _ = nearest_neighbor_tour(
                graph, "Depot", stops, return_to_depot=True)
            t4 = time.perf_counter()

            sort_t += (t1 - t0) * 1000.0
            dp_t += (t2 - t1) * 1000.0
            dijkstra_t += (t3 - t2) * 1000.0
            tour_t += (t4 - t3) * 1000.0

        row = {
            "nodes": float(n_nodes),
            "parcels": float(n_parcels),
            "capacity": float(cap),
            "sort_ms": sort_t / repeats,
            "dp_ms": dp_t / repeats,
            "dijkstra_ms": dijkstra_t / repeats,
            "tour_ms": tour_t / repeats,
        }
        row["total_ms"] = row["sort_ms"] + row["dp_ms"] + \
            row["dijkstra_ms"] + row["tour_ms"]
        rows.append(row)

    return rows


def plot_runtime_chart(rows: List[Dict[str, float]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    labels = [f"{int(r['parcels'])}P/{int(r['nodes'])}N" for r in rows]
    x = list(range(len(labels)))

    plt.figure(figsize=(10, 6))
    plt.plot(x, [r["sort_ms"] for r in rows], marker="o", label="Merge Sort")
    plt.plot(x, [r["dp_ms"] for r in rows],
             marker="s", label="0/1 Knapsack DP")
    plt.plot(x, [r["dijkstra_ms"] for r in rows], marker="^", label="Dijkstra")
    plt.plot(x, [r["tour_ms"] for r in rows],
             marker="d", label="Nearest-Neighbor Tour")
    plt.plot(x, [r["total_ms"] for r in rows],
             marker="x", linestyle="--", label="Total")

    plt.xticks(x, labels)
    plt.xlabel("Input Scale (Parcels / Nodes)")
    plt.ylabel("Average Runtime (ms)")
    plt.title("Mini-Courier Planner Runtime Scaling")
    plt.legend()
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def main() -> None:
    configs = [
        (6, 8, 15),
        (15, 20, 25),
        (30, 50, 35),
        (51, 120, 40),
        (80, 180, 60),
    ]
    rows = run_benchmarks(configs, repeats=3, seed=42)

    print(f"{'Scale':<12} | {'Sort':>8} | {'DP':>8} | {'Dijkstra':>9} | {'Tour':>8} | {'Total':>8}")
    print("-" * 66)
    for r in rows:
        scale = f"{int(r['parcels'])}P/{int(r['nodes'])}N"
        print(
            f"{scale:<12} | {r['sort_ms']:8.4f} | {r['dp_ms']:8.4f} | "
            f"{r['dijkstra_ms']:9.4f} | {r['tour_ms']:8.4f} | {r['total_ms']:8.4f}"
        )

    chart_file = CHARTS_DIR / "runtime_comparison.png"
    plot_runtime_chart(rows, chart_file)
    print(f"\nChart saved to {chart_file}")


if __name__ == "__main__":
    main()
