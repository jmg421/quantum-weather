"""Encode weather station placement as a QAOA optimization problem.

Each candidate station = 1 qubit.
Overlapping coverage zones = conflict edges (redundant placement penalized).
Node weights = coverage value (terrain difficulty, population density, forecast gap).
QPU finds the maximum-weight independent set = optimal station placement.
"""

import numpy as np
from dataclasses import dataclass
from braket.circuits import Circuit


@dataclass
class Station:
    """Candidate weather station location."""
    id: str
    lat: float
    lon: float
    coverage_km: float  # radius of useful coverage
    value: float        # importance weight (population, forecast gap, etc.)


@dataclass
class WeatherGrid:
    """A set of candidate stations with conflict structure."""
    stations: list[Station]
    edges: list[tuple[int, int]]      # pairs of conflicting (overlapping) stations
    edge_weights: list[float]         # overlap magnitude

    @property
    def n(self) -> int:
        return len(self.stations)


def build_grid(stations: list[Station]) -> WeatherGrid:
    """Build conflict graph from station coverage overlaps."""
    n = len(stations)
    edges, weights = [], []
    for i in range(n):
        for j in range(i + 1, n):
            dist = _haversine(stations[i].lat, stations[i].lon,
                              stations[j].lat, stations[j].lon)
            overlap = (stations[i].coverage_km + stations[j].coverage_km) - dist
            if overlap > 0:
                edges.append((i, j))
                weights.append(overlap / max(stations[i].coverage_km, stations[j].coverage_km))
    return WeatherGrid(stations=stations, edges=edges, edge_weights=weights)


def build_qaoa_circuit(grid: WeatherGrid, layers: int = 2,
                       gamma: float = 0.75, beta: float = 0.35,
                       penalty: float = 2.0) -> Circuit:
    """Build QAOA circuit for the weather station MIS problem."""
    n = grid.n
    node_weights = np.array([s.value for s in grid.stations])
    node_weights = node_weights / node_weights.max()

    circuit = Circuit()
    for q in range(n):
        circuit.h(q)

    for layer in range(layers):
        g = gamma * (layer + 1) / layers
        b = beta * (layers - layer) / layers
        # Cost unitary
        for i in range(n):
            circuit.rz(i, 2 * g * node_weights[i])
        for (i, j), w in zip(grid.edges, grid.edge_weights):
            circuit.cnot(i, j)
            circuit.rz(j, -2 * g * penalty * w)
            circuit.cnot(i, j)
        # Mixer unitary
        for i in range(n):
            circuit.rx(i, 2 * b)

    return circuit


def decode_results(grid: WeatherGrid, counts: dict, penalty: float = 2.0) -> dict:
    """Decode measurement results into station placement recommendation."""
    n = grid.n
    node_weights = np.array([s.value for s in grid.stations])
    node_weights = node_weights / node_weights.max()

    best_score, best_bits = -np.inf, None
    scores = np.zeros(n)

    for bitstring, count in counts.items():
        bits = np.array([int(b) for b in bitstring[:n]])
        score = np.dot(bits, node_weights)
        for (i, j), w in zip(grid.edges, grid.edge_weights):
            if bits[i] == 1 and bits[j] == 1:
                score -= penalty * w
        if score > best_score:
            best_score, best_bits = score, bits
        for i in range(n):
            if bits[i] == 1:
                scores[i] += score * count

    if scores.max() > 0:
        scores /= scores.max()

    ranked = np.argsort(-scores)
    selected = [i for i in range(n) if best_bits[i] == 1]

    return {
        "ranked_stations": [grid.stations[i].id for i in ranked],
        "selected_stations": [grid.stations[i].id for i in selected],
        "scores": {grid.stations[i].id: round(float(scores[i]), 4) for i in ranked},
        "best_score": round(float(best_score), 4),
        "best_bitstring": best_bits.tolist(),
    }


def _haversine(lat1, lon1, lat2, lon2) -> float:
    """Distance in km between two lat/lon points."""
    R = 6371.0
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)
    a = (np.sin(dlat / 2) ** 2 +
         np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(dlon / 2) ** 2)
    return R * 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))
