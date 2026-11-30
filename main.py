import argparse
import json
from pathlib import Path
import random
from typing import Any, Dict, List

from graph_routing import dijkstra_shortest_paths, nearest_neighbor_tour, reconstruct_path
from knapsack import format_dp_table, knapsack_pack_parcels
from models import Graph, Parcel, TripPlan
from sorting import merge_sort_parcels


BASE_DIR = Path(__file__).parent
DATASETS_DIR = BASE_DIR / "datasets"
OUTPUTS_DIR = BASE_DIR / "outputs"


def generate_large_dataset(path: Path, seed: int = 42) -> Dict[str, Any]:
    """Generate a reproducible large dataset: 51 nodes, 120 parcels, 40 kg capacity."""
    rng = random.Random(seed)
    num_nodes = 51
    nodes = ["Depot"] + [f"N{i}" for i in range(1, num_nodes)]
    graph: Dict[str, List[List[Any]]] = {u: [] for u in nodes}

    for i in range(1, num_nodes):
        u, v = nodes[i - 1], nodes[i]
        w = rng.randint(2, 15)
        graph[u].append([v, w])
        graph[v].append([u, w])

    for u in nodes:
        for _ in range(rng.randint(1, 3)):
            v = rng.choice(nodes)
            if v != u and all(edge[0] != v for edge in graph[u]):
                w = rng.randint(3, 25)
                graph[u].append([v, w])
                graph[v].append([u, w])

    dest_pool = nodes[1:]
    parcels = [
        {
            "parcel_id": f"P{idx + 1:03d}",
            "destination": rng.choice(dest_pool),
            "weight": rng.randint(1, 12),
            "priority": rng.randint(10, 100),
            "deadline_hour": rng.randint(1, 12),
        }
        for idx in range(120)
    ]

    payload = {
        "depot": "Depot",
        "trip_capacity": 40,
        "return_to_depot": True,
        "graph": graph,
        "parcels": parcels,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return payload


def load_dataset(dataset_arg: str) -> Dict[str, Any]:
    if dataset_arg == "small":
        path = DATASETS_DIR / "small_dataset.json"
    elif dataset_arg == "large":
        path = DATASETS_DIR / "large_dataset.json"
        if not path.exists():
            return generate_large_dataset(path)
    else:
        path = Path(dataset_arg)

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def run_pipeline(raw: Dict[str, Any], include_dp_table: bool = True) -> tuple[TripPlan, str]:
    depot: str = raw["depot"]
    capacity: int = int(raw["trip_capacity"])
    return_to_depot: bool = bool(raw.get("return_to_depot", True))
    graph: Graph = {
        node: [(nbr, float(wt)) for nbr, wt in edges]
        for node, edges in raw["graph"].items()
    }
    parcels = [Parcel(**item) for item in raw["parcels"]]

    sorted_parcels = merge_sort_parcels(parcels)
    max_priority, packed_parcels, dp = knapsack_pack_parcels(
        sorted_parcels, capacity)
    total_weight = sum(p.weight for p in packed_parcels)

    dists, parents = dijkstra_shortest_paths(graph, depot)
    stops = [p.destination for p in packed_parcels]
    route, total_distance = nearest_neighbor_tour(
        graph, depot, stops, return_to_depot=return_to_depot
    )

    # Correctness checks
    assert sum(p.weight for p in packed_parcels) <= capacity
    assert sum(p.priority for p in packed_parcels) == max_priority
    assert route[0] == depot
    if return_to_depot:
        assert route[-1] == depot

    plan = TripPlan(
        depot=depot,
        capacity=capacity,
        sorted_parcels=sorted_parcels,
        packed_parcels=packed_parcels,
        max_priority=max_priority,
        total_weight=total_weight,
        route=route,
        total_distance=total_distance,
        shortest_from_depot=dists,
    )

    lines: List[str] = []
    lines.append(f"=== SORTED PARCELS ({len(sorted_parcels)} total) ===")
    for p in sorted_parcels:
        lines.append(
            f"  {p.parcel_id} -> dest={p.destination}, wt={p.weight}kg, "
            f"prio={p.priority}, deadline={p.deadline_hour}h"
        )

    if include_dp_table and len(sorted_parcels) <= 15 and capacity <= 30:
        lines.append("\n=== 0/1 KNAPSACK DP TABLE ===")
        lines.append(format_dp_table(dp, sorted_parcels, capacity))

    lines.append(
        f"\n=== PACKED TRIP PLAN (Priority: {plan.max_priority}, "
        f"Weight: {plan.total_weight}/{plan.capacity}kg) ==="
    )
    for p in plan.packed_parcels:
        lines.append(
            f"  {p.parcel_id} -> dest={p.destination}, wt={p.weight}kg, prio={p.priority}")

    lines.append(f"\n=== SHORTEST PATHS FROM {depot.upper()} ===")
    for node, d in list(dists.items())[:12]:
        lines.append(
            f"  {depot} -> {node}: dist={d}, path={' -> '.join(reconstruct_path(parents, node))}")
    if len(dists) > 12:
        lines.append(f"  ... ({len(dists) - 12} more nodes computed)")

    lines.append("\n=== DELIVERY ROUTE ===")
    lines.append(f"  Order: {' -> '.join(plan.route)}")
    lines.append(f"  Total Distance: {plan.total_distance}")
    lines.append("\n=== VERIFICATION: ALL CHECKS PASSED ===")

    return plan, "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Mini-Courier Planner CLI")
    parser.add_argument(
        "--dataset",
        default="small",
        help="Dataset name ('small', 'large') or path to JSON dataset.",
    )
    parser.add_argument(
        "--save-sample",
        action="store_true",
        help="Save output to outputs/sample_execution_output.txt.",
    )
    parser.add_argument(
        "--generate-large",
        action="store_true",
        help="Regenerate datasets/large_dataset.json (51 nodes, 120 parcels, 40 kg).",
    )
    args = parser.parse_args()

    if args.generate_large:
        generate_large_dataset(DATASETS_DIR / "large_dataset.json")
        print("Generated datasets/large_dataset.json")

    raw = load_dataset(args.dataset)
    _, report = run_pipeline(raw, include_dp_table=(args.dataset == "small"))
    print(report)

    if args.save_sample:
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
        out_file = OUTPUTS_DIR / "sample_execution_output.txt"
        out_file.write_text(report + "\n", encoding="utf-8")
        print(f"\nSaved execution trace to {out_file}")


if __name__ == "__main__":
    main()
