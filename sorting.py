from typing import List
from models import Parcel


def merge_sort_parcels(parcels: List[Parcel]) -> List[Parcel]:
    """
    Sort parcels using Merge Sort by earliest deadline first (ascending),
    breaking ties by highest priority (descending).
    Time: O(n log n) | Space: O(n)
    """
    if len(parcels) <= 1:
        return parcels[:]

    mid = len(parcels) // 2
    left = merge_sort_parcels(parcels[:mid])
    right = merge_sort_parcels(parcels[mid:])
    return _merge(left, right)


def _merge(left: List[Parcel], right: List[Parcel]) -> List[Parcel]:
    result: List[Parcel] = []
    i = j = 0

    while i < len(left) and j < len(right):
        left_key = (left[i].deadline_hour, -left[i].priority)
        right_key = (right[j].deadline_hour, -right[j].priority)
        if left_key <= right_key:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result
