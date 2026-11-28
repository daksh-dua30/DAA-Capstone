import csv
from pathlib import Path
import random
import time
from typing import Dict, List

import matplotlib.pyplot as plt

from planner import (
    Graph,
    Parcel,
    dijkstra_shortest_paths,
    knapsack_pack_parcels,
    merge_sort_parcels,
    nearest_neighbor_route,
)


def generate_synthetic_instance(
    num_nodes: int, num_parcels: int, capacity: int, seed: int
) -> tuple[Graph, List[Parcel]]:
    rng = random.Random(seed)
    nodes = ["Depot"] + [f"N{i}" for i in range(1, num_nodes)]
    graph: Graph = {u: [] for u in nodes}

    # Ensure connected backbone so paths exist
    for i in range(1, num_nodes):
        u = nodes[i - 1]
        v = nodes[i]
        w = float(rng.randint(1, 15))
        graph[u].append((v, w))
        graph[v].append((u, w))

    # Add extra random edges for realistic road connectivity
    for u in nodes:
        extra_edges = rng.randint(1, min(3, max(1, num_nodes - 1)))
        for _ in range(extra_edges):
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


def benchmark_sizes(
    sizes: List[tuple[int, int, int]], repeats: int = 3, seed: int = 42
) -> List[Dict[str, float]]:
    """
    `sizes` is a list of (num_nodes, num_parcels, capacity) tuples.
    Returns average runtimes in milliseconds per size.
    """
    results: List[Dict[str, float]] = []

    for idx, (n_nodes, n_parcels, cap) in enumerate(sizes):
        sort_ms = dp_ms = dijkstra_ms = route_ms = 0.0

        for r in range(repeats):
            graph, parcels = generate_synthetic_instance(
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
            _, _ = nearest_neighbor_route(
                graph, "Depot", stops, return_to_depot=True)
            t4 = time.perf_counter()

            sort_ms += (t1 - t0) * 1000
            dp_ms += (t2 - t1) * 1000
            dijkstra_ms += (t3 - t2) * 1000
            route_ms += (t4 - t3) * 1000

        row = {
            "nodes": float(n_nodes),
            "parcels": float(n_parcels),
            "capacity": float(cap),
            "sort_ms": sort_ms / repeats,
            "dp_ms": dp_ms / repeats,
            "dijkstra_ms": dijkstra_ms / repeats,
            "route_ms": route_ms / repeats,
        }
        row["total_ms"] = row["sort_ms"] + row["dp_ms"] + \
            row["dijkstra_ms"] + row["route_ms"]
        results.append(row)

    return results


def save_results_and_chart(results: List[Dict[str, float]], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "benchmark_results.csv"
    chart_path = out_dir / "runtime_comparison.png"

    fieldnames = [
        "nodes",
        "parcels",
        "capacity",
        "sort_ms",
        "dp_ms",
        "dijkstra_ms",
        "route_ms",
        "total_ms",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    labels = [f"{int(r['parcels'])}P / {int(r['nodes'])}N" for r in results]
    x = range(len(labels))

    plt.figure(figsize=(10, 6))
    plt.plot(x, [r["sort_ms"]
             for r in results], marker="o", label="Merge Sort")
    plt.plot(x, [r["dp_ms"] for r in results],
             marker="s", label="0/1 Knapsack DP")
    plt.plot(x, [r["dijkstra_ms"] for r in results],
             marker="^", label="Dijkstra (Single Source)")
    plt.plot(x, [r["route_ms"] for r in results],
             marker="d", label="Nearest-Neighbor Route")
    plt.plot(x, [r["total_ms"] for r in results], marker="x",
             linestyle="--", label="Total Pipeline")

    plt.xticks(list(x), labels)
    plt.xlabel("Dataset Scale (Parcels / Graph Nodes)")
    plt.ylabel("Average Runtime (ms)")
    plt.title("Mini-Courier Planner: Algorithmic Runtime Scaling")
    plt.legend()
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    plt.savefig(chart_path, dpi=200)
    plt.close()

    print(f"\nSaved benchmark CSV to: {csv_path}")
    print(f"Saved runtime chart to: {chart_path}")


def main() -> None:
    # Small to larger input sizes
    configs = [
        (6, 5, 10),
        (15, 15, 25),
        (30, 30, 50),
        (60, 60, 100),
        (100, 100, 150),
        (150, 200, 250),
    ]
    results = benchmark_sizes(configs, repeats=3, seed=42)

    print("\n=== BENCHMARK RUNTIME COMPARISON (ms) ===")
    print(
        f"{'Scale':<12} | {'Sort':>8} | {'DP':>8} | {'Dijkstra':>9} | {'Route':>8} | {'Total':>8}"
    )
    print("-" * 66)
    for r in results:
        scale = f"{int(r['parcels'])}P/{int(r['nodes'])}N"
        print(
            f"{scale:<12} | {r['sort_ms']:8.4f} | {r['dp_ms']:8.4f} | "
            f"{r['dijkstra_ms']:9.4f} | {r['route_ms']:8.4f} | {r['total_ms']:8.4f}"
        )

    save_results_and_chart(results, Path(__file__).parent / "outputs")


if __name__ == "__main__":
    main()
