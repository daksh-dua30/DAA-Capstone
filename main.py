import json
from pathlib import Path
from typing import List

from planner import (
    Graph,
    Parcel,
    dijkstra_shortest_paths,
    knapsack_pack_parcels,
    merge_sort_parcels,
    nearest_neighbor_route,
    reconstruct_path,
)


def print_dp_table(dp: List[List[int]], parcels: List[Parcel], capacity: int) -> None:
    header = "Row\\Cap | " + " ".join(f"{c:3d}" for c in range(capacity + 1))
    print("\n=== 0/1 KNAPSACK DP TABLE (Max Priority) ===")
    print(header)
    print("-" * len(header))
    for i, row in enumerate(dp):
        if i == 0:
            label = "Base (0)"
        else:
            p = parcels[i - 1]
            label = f"{p.parcel_id} (w={p.weight},v={p.priority})"
        print(f"{label:<18} | " + " ".join(f"{val:3d}" for val in row))


def verify_correctness(
    sorted_parcels: List[Parcel],
    packed: List[Parcel],
    max_priority: int,
    capacity: int,
    depot: str,
    return_to_depot: bool,
    route: List[str],
    total_dist: float,
) -> None:
    # 1. Check sorting order: (deadline_hour ASC, priority DESC)
    keys = [(p.deadline_hour, -p.priority) for p in sorted_parcels]
    assert keys == sorted(keys), "Sorting check failed!"

    # 2. Check weight capacity & priority sum
    packed_weight = sum(p.weight for p in packed)
    packed_priority = sum(p.priority for p in packed)
    assert packed_weight <= capacity, f"Capacity exceeded: {packed_weight} > {capacity}"
    assert packed_priority == max_priority, f"Priority mismatch: {packed_priority} != {max_priority}"

    # 3. Check route starts at depot, covers packed destinations, and returns if enabled
    assert route and route[0] == depot, f"Route must start at {depot}"
    if return_to_depot:
        assert route[-1] == depot, f"Route must end at {depot}"
    packed_dests = {p.destination for p in packed}
    assert packed_dests.issubset(
        set(route)), "Route missing one or more packed destinations"
    assert total_dist >= 0 and total_dist != float(
        "inf"), "Invalid route distance"

    print("\n=== CORRECTNESS ASSERTIONS ===")
    print(f"  [PASS] Sorting order verified ({len(sorted_parcels)} parcels)")
    print(
        f"  [PASS] Capacity & priority verified ({packed_weight}/{capacity}kg, priority={packed_priority})")
    print(
        f"  [PASS] Route & distance verified ({len(route)} stops, total_dist={total_dist})")


def run_edge_cases(graph: Graph, depot: str) -> None:
    """Verify boundary conditions: zero capacity, capacity boundary fit, and tie-breaking."""
    print("\n=== EDGE CASE TESTS ===")

    # Case 1: Tie-breaking & zero trip capacity -> nothing packed, Depot-only route
    tie_and_fit_parcels = [
        Parcel("E1", "B", weight=4, priority=60, deadline_hour=2),
        Parcel("E2", "C", weight=6, priority=70, deadline_hour=2),
        Parcel("E3", "A", weight=5, priority=70, deadline_hour=1),
    ]
    sorted_e = merge_sort_parcels(tie_and_fit_parcels)
    assert [p.parcel_id for p in sorted_e] == [
        "E3", "E2", "E1"], "Tie-break sort failed"

    max_p_zero, packed_zero, _ = knapsack_pack_parcels(sorted_e, capacity=0)
    route_zero, dist_zero = nearest_neighbor_route(
        graph, depot, [p.destination for p in packed_zero], return_to_depot=True
    )
    assert max_p_zero == 0 and packed_zero == [], "Zero capacity should pack nothing"
    assert route_zero == [
        depot] and dist_zero == 0.0, "Empty stop list should stay at depot"
    print("  [PASS] Case 1: Zero capacity & tie-breaking (deadline ASC, priority DESC)")

    # Case 2: Capacity=10 with max priority 130 (E3 + E1 = 9kg, priority 130)
    max_p_exact, packed_exact, _ = knapsack_pack_parcels(sorted_e, capacity=10)
    packed_wt = sum(p.weight for p in packed_exact)
    assert packed_wt <= 10, f"Exceeded capacity 10: {packed_wt}"
    assert max_p_exact == 130, f"Expected max priority 130, got {max_p_exact}"
    print(
        f"  [PASS] Case 2: Capacity boundary check ({packed_wt}/10kg, max priority=130)")


def main() -> None:
    data_path = Path(__file__).parent / "data" / "sample_data.json"
    with data_path.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    depot: str = raw["depot"]
    trip_capacity: int = raw["trip_capacity"]
    return_to_depot: bool = raw.get("return_to_depot", True)
    graph: Graph = {
        node: [(nbr, float(wt)) for nbr, wt in edges]
        for node, edges in raw["graph"].items()
    }
    parcels = [Parcel(**item) for item in raw["parcels"]]

    # Phase 2: Sort & Pack
    sorted_parcels = merge_sort_parcels(parcels)
    max_priority, packed, dp = knapsack_pack_parcels(
        sorted_parcels, trip_capacity)

    print("=== SORTED PARCELS (DEADLINE, PRIORITY) ===")
    for p in sorted_parcels:
        print(
            f"  {p.parcel_id} -> dest={p.destination}, wt={p.weight}kg, "
            f"prio={p.priority}, deadline={p.deadline_hour}h"
        )

    print_dp_table(dp, sorted_parcels, trip_capacity)

    print(
        f"\n=== PACKED PARCELS (Max Priority: {max_priority}, Cap: {trip_capacity}kg) ===")
    for p in packed:
        print(
            f"  {p.parcel_id} -> dest={p.destination}, wt={p.weight}kg, prio={p.priority}")

    # Phase 3: Shortest Paths & Route
    dists, parents = dijkstra_shortest_paths(graph, depot)
    print(f"\n=== SHORTEST PATHS FROM {depot.upper()} ===")
    for node, d in dists.items():
        print(
            f"  {depot} -> {node}: dist={d}, path={' -> '.join(reconstruct_path(parents, node))}")

    stops = [p.destination for p in packed]
    route, total_dist = nearest_neighbor_route(
        graph, depot, stops, return_to_depot=return_to_depot)
    print("\n=== DELIVERY ROUTE ===")
    print(f"  Order: {' -> '.join(route)}")
    print(f"  Total Distance: {total_dist}")

    # Phase 4: Correctness & boundary tests
    verify_correctness(
        sorted_parcels=sorted_parcels,
        packed=packed,
        max_priority=max_priority,
        capacity=trip_capacity,
        depot=depot,
        return_to_depot=return_to_depot,
        route=route,
        total_dist=total_dist,
    )
    run_edge_cases(graph, depot)


if __name__ == "__main__":
    main()
