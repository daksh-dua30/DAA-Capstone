from typing import List, Tuple
from models import Parcel


def knapsack_pack_parcels(
    parcels: List[Parcel], capacity: int
) -> Tuple[int, List[Parcel], List[List[int]]]:
    """
    0/1 Knapsack Dynamic Programming to maximize total priority within integer weight capacity.
    Returns: (max_priority, selected_parcels, dp_table)
    Time: O(n * W) | Space: O(n * W)
    """
    if capacity < 0:
        raise ValueError("Capacity cannot be negative.")

    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wt = parcels[i - 1].weight
        prio = parcels[i - 1].priority
        for cap in range(capacity + 1):
            if wt <= cap:
                dp[i][cap] = max(dp[i - 1][cap], dp[i - 1][cap - wt] + prio)
            else:
                dp[i][cap] = dp[i - 1][cap]

    selected: List[Parcel] = []
    rem_cap = capacity
    for i in range(n, 0, -1):
        if dp[i][rem_cap] != dp[i - 1][rem_cap]:
            item = parcels[i - 1]
            selected.append(item)
            rem_cap -= item.weight

    selected.reverse()
    return dp[n][capacity], selected, dp


def format_dp_table(dp: List[List[int]], parcels: List[Parcel], capacity: int) -> str:
    """Render a readable ASCII representation of the 0/1 Knapsack DP table."""
    lines: List[str] = []
    header = "Row\\Cap | " + " ".join(f"{c:3d}" for c in range(capacity + 1))
    lines.append(header)
    lines.append("-" * len(header))

    for i, row in enumerate(dp):
        if i == 0:
            label = "Base (0)"
        else:
            p = parcels[i - 1]
            label = f"{p.parcel_id} (w={p.weight},p={p.priority})"
        lines.append(f"{label:<18} | " + " ".join(f"{val:3d}" for val in row))

    return "\n".join(lines)
