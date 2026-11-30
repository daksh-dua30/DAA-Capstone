import heapq
from typing import Dict, List, Tuple
from models import Graph


def dijkstra_shortest_paths(
    graph: Graph, start: str
) -> Tuple[Dict[str, float], Dict[str, str | None]]:
    """
    Compute single-source shortest path distances and parent pointers from `start`
    using a min-heap (non-negative edge weights).
    Time: O((V + E) log V) | Space: O(V)
    """
    if start not in graph:
        raise ValueError(f"Start node '{start}' not found in graph.")

    distances: Dict[str, float] = {node: float("inf") for node in graph}
    parents: Dict[str, str | None] = {node: None for node in graph}
    distances[start] = 0.0

    pq: List[Tuple[float, str]] = [(0.0, start)]

    while pq:
        curr_dist, u = heapq.heappop(pq)
        if curr_dist > distances[u]:
            continue

        for neighbor, weight in graph.get(u, []):
            if weight < 0:
                raise ValueError(
                    "Dijkstra requires non-negative edge weights.")
            new_dist = curr_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                parents[neighbor] = u
                heapq.heappush(pq, (new_dist, neighbor))

    return distances, parents


def reconstruct_path(parents: Dict[str, str | None], target: str) -> List[str]:
    """Reconstruct shortest path from source to `target` using parent pointers."""
    path: List[str] = []
    curr: str | None = target
    while curr is not None:
        path.append(curr)
        curr = parents[curr]
    path.reverse()
    return path


def nearest_neighbor_tour(
    graph: Graph, depot: str, stops: List[str], return_to_depot: bool = True
) -> Tuple[List[str], float]:
    """
    Construct a delivery tour starting at `depot` across unique target `stops`
    by greedily picking the closest unvisited stop via Dijkstra shortest paths.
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
            raise ValueError(f"No path from '{current}' to '{next_stop}'.")

        total_distance += leg_dist
        route.append(next_stop)
        current = next_stop
        unvisited.remove(next_stop)

    if return_to_depot and current != depot:
        dist_map, _ = dijkstra_shortest_paths(graph, current)
        back_dist = dist_map.get(depot, float("inf"))
        if back_dist == float("inf"):
            raise ValueError(f"No return path from '{current}' to '{depot}'.")
        total_distance += back_dist
        route.append(depot)

    return route, total_distance
