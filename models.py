from dataclasses import dataclass, field
from typing import Dict, List, Tuple

Graph = Dict[str, List[Tuple[str, float]]]


@dataclass
class Parcel:
    parcel_id: str
    destination: str
    weight: int
    priority: int
    deadline_hour: int


@dataclass
class TripPlan:
    depot: str
    capacity: int
    sorted_parcels: List[Parcel]
    packed_parcels: List[Parcel]
    max_priority: int
    total_weight: int
    route: List[str]
    total_distance: float
    shortest_from_depot: Dict[str, float] = field(default_factory=dict)
