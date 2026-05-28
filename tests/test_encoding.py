"""Tests for the weather grid encoding and QAOA pipeline."""

import math

import numpy as np
import pytest

from quantum_weather.encoding import (
    Station,
    WeatherGrid,
    build_grid,
    build_qaoa_circuit,
    decode_results,
    _haversine,
)


# -- Haversine ---------------------------------------------------------------

def test_haversine_zero_distance():
    assert _haversine(40.0, -74.0, 40.0, -74.0) == pytest.approx(0.0, abs=1e-9)


def test_haversine_known_distance_nyc_to_la():
    # NYC (40.7128, -74.0060) → LA (34.0522, -118.2437) ≈ 3936 km
    d = _haversine(40.7128, -74.0060, 34.0522, -118.2437)
    assert d == pytest.approx(3936.0, rel=0.01)


def test_haversine_symmetry():
    a = _haversine(10.0, 20.0, 30.0, 40.0)
    b = _haversine(30.0, 40.0, 10.0, 20.0)
    assert a == pytest.approx(b)


# -- build_grid --------------------------------------------------------------

def _stations_close():
    # Two stations ~1km apart, both with 50km coverage → big overlap.
    return [
        Station("a", 40.0000, -74.0000, coverage_km=50.0, value=1.0),
        Station("b", 40.0090, -74.0000, coverage_km=50.0, value=2.0),
    ]


def _stations_far():
    return [
        Station("a", 40.0, -74.0, coverage_km=10.0, value=1.0),
        Station("b", 50.0, -74.0, coverage_km=10.0, value=1.0),
    ]


def test_build_grid_creates_edge_when_overlapping():
    grid = build_grid(_stations_close())
    assert grid.n == 2
    assert grid.edges == [(0, 1)]
    assert len(grid.edge_weights) == 1
    assert 0.0 < grid.edge_weights[0] <= 2.0


def test_build_grid_no_edges_when_far_apart():
    grid = build_grid(_stations_far())
    assert grid.n == 2
    assert grid.edges == []
    assert grid.edge_weights == []


def test_build_grid_triangle():
    # Three nearby stations: expect all 3 pairwise edges.
    stations = [
        Station("a", 40.0, -74.0, 50.0, 1.0),
        Station("b", 40.005, -74.0, 50.0, 1.0),
        Station("c", 40.0, -74.005, 50.0, 1.0),
    ]
    grid = build_grid(stations)
    assert sorted(grid.edges) == [(0, 1), (0, 2), (1, 2)]


# -- build_qaoa_circuit ------------------------------------------------------

def test_build_qaoa_circuit_qubit_count():
    grid = build_grid(_stations_close())
    circuit = build_qaoa_circuit(grid, layers=1)
    assert circuit.qubit_count == grid.n


def test_build_qaoa_circuit_layers_increase_depth():
    grid = build_grid(_stations_close())
    c1 = build_qaoa_circuit(grid, layers=1)
    c3 = build_qaoa_circuit(grid, layers=3)
    # More layers must produce more instructions.
    assert len(c3.instructions) > len(c1.instructions)


def test_build_qaoa_circuit_no_edges_still_valid():
    grid = build_grid(_stations_far())
    circuit = build_qaoa_circuit(grid, layers=2)
    assert circuit.qubit_count == 2
    assert len(circuit.instructions) > 0


# -- decode_results ----------------------------------------------------------

def test_decode_results_picks_higher_value_station():
    """With a conflict edge, the high-value station should be selected."""
    grid = build_grid(_stations_close())  # b has value=2.0, a has value=1.0
    counts = {
        "01": 800,  # only b selected → score = 1.0 (normalized)
        "10": 100,  # only a selected → score = 0.5
        "11": 50,   # both → score = 1.5 - penalty*w (negative-ish)
        "00": 50,   # none → 0
    }
    result = decode_results(grid, counts, penalty=2.0)
    assert "b" in result["selected_stations"]
    assert "a" not in result["selected_stations"]
    assert result["best_bitstring"] == [0, 1]


def test_decode_results_keys_present():
    grid = build_grid(_stations_close())
    counts = {"01": 1000}
    result = decode_results(grid, counts)
    for key in ("ranked_stations", "selected_stations", "scores",
                "best_score", "best_bitstring"):
        assert key in result
    assert set(result["scores"].keys()) == {"a", "b"}


def test_decode_results_independent_set_no_conflict():
    """With no edges, selecting all stations is optimal."""
    grid = build_grid(_stations_far())
    counts = {"11": 1000, "00": 1, "10": 1, "01": 1}
    result = decode_results(grid, counts)
    assert result["best_bitstring"] == [1, 1]
    assert set(result["selected_stations"]) == {"a", "b"}


def test_decode_results_penalty_punishes_conflicts():
    grid = build_grid(_stations_close())
    counts_low = {"11": 1000}  # forced conflict
    res_low_pen = decode_results(grid, counts_low, penalty=0.0)
    res_high_pen = decode_results(grid, counts_low, penalty=10.0)
    assert res_high_pen["best_score"] < res_low_pen["best_score"]


# -- WeatherGrid dataclass ---------------------------------------------------

def test_weather_grid_n_property():
    grid = WeatherGrid(stations=_stations_close(), edges=[(0, 1)], edge_weights=[0.5])
    assert grid.n == 2
