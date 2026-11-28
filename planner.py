from dataclasses import dataclass
import heapq
from typing import Dict, List, Tuple


@dataclass
class Parcel:
    parcel_id: str
    destination: str
    weight: int
    priority: int
    deadline_hour: int


def merge_sort_parcels(parcels: List[Parcel]) -> List[Parcel]:
    """Sort parcels by earliest deadline first, then highest priority."""
    if len(parcels) <= 1:
        return parcels[:]

    mid = len(parcels) // 2
    left = merge_sort_parcels(parcels[:mid])
    right = merge_sort_parcels(parcels[mid:])
    return _merge_parcels(left, right)


def _merge_parcels(left: List[Parcel], right: List[Parcel]) -> List[Parcel]:
    merged: List[Parcel] = []
    i = j = 0

    while i < len(left) and j < len(right):
        # Earlier deadline comes first; tie-break with higher priority
        left_first = (left[i].deadline_hour, -left[i].priority) <= (
            right[j].deadline_hour,
            -right[j].priority,
        )
        if left_first:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def knapsack_pack_parcels(
    sorted_parcels: List[Parcel], capacity: int
) -> Tuple[int, List[Parcel], List[List[int]]]:
    """
    0/1 Knapsack DP to maximize total priority within integer weight capacity.
    Returns: (max_priority, selected_parcels, dp_table)
    """
    n = len(sorted_parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        w = sorted_parcels[i - 1].weight
        val = sorted_parcels[i - 1].priority
        for cap in range(capacity + 1):
            if w <= cap:
                dp[i][cap] = max(dp[i - 1][cap], dp[i - 1][cap - w] + val)
            else:
                dp[i][cap] = dp[i - 1][cap]

    # Backtrack to find which parcels were packed
    selected: List[Parcel] = []
    rem_cap = capacity
    for i in range(n, 0, -1):
        if dp[i][rem_cap] != dp[i - 1][rem_cap]:
            parcel = sorted_parcels[i - 1]
            selected.append(parcel)
            rem_cap -= parcel.weight

    selected.reverse()
    return dp[n][capacity], selected, dp


Graph = Dict[str, List[Tuple[str, float]]]


def dijkstra_shortest_paths(
    graph: Graph, start: str
) -> Tuple[Dict[str, float], Dict[str, str | None]]:
    """Compute shortest distances and parent pointers from `start` using a min-heap."""
    distances: Dict[str, float] = {node: float("inf") for node in graph}
    parents: Dict[str, str | None] = {node: None for node in graph}
    distances[start] = 0.0

    pq: List[Tuple[float, str]] = [(0.0, start)]

    while pq:
        curr_dist, u = heapq.heappop(pq)
        if curr_dist > distances[u]:
            continue

        for neighbor, weight in graph.get(u, []):
            new_dist = curr_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                parents[neighbor] = u
                heapq.heappush(pq, (new_dist, neighbor))

    return distances, parents


def reconstruct_path(parents: Dict[str, str | None], target: str) -> List[str]:
    """Rebuild node-by-node path from source to `target`."""
    path: List[str] = []
    curr: str | None = target
    while curr is not None:
        path.append(curr)
        curr = parents[curr]
    path.reverse()
    return path


def nearest_neighbor_route(
    graph: Graph, depot: str, stops: List[str], return_to_depot: bool = True
) -> Tuple[List[str], float]:
    """
    Approximate TSP route starting at `depot` across unique `stops`
    using shortest-path distances from Dijkstra.
    """
    unvisited = set(stops)
    unvisited.discard(depot)

    current = depot
    route = [depot]
    total_distance = 0.0

    while unvisited:
        dist_map, _ = dijkstra_shortest_paths(graph, current)
        next_stop = min(unvisited, key=lambda s: dist_map.get(s, float("inf")))
        leg_dist = dist_map.get(next_stop, float("inf"))

        if leg_dist == float("inf"):
            raise ValueError(f"No path from '{current}' to '{next_stop}'")

        total_distance += leg_dist
        route.append(next_stop)
        current = next_stop
        unvisited.remove(next_stop)

    if return_to_depot and current != depot:
        dist_map, _ = dijkstra_shortest_paths(graph, current)
        back_dist = dist_map.get(depot, float("inf"))
        if back_dist == float("inf"):
            raise ValueError(
                f"No return path from '{current}' to depot '{depot}'")
        total_distance += back_dist
        route.append(depot)

    return route, total_distance
