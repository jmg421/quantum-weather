"""Tests for the device catalog."""

import pytest

from quantum_weather.devices import DEVICES, QUBIT_LIMITS, RECOMMENDED, get_device


def test_devices_catalog_keys():
    expected = {"sv1", "tn1", "dm1", "iqm_garnet", "quera_aquila"}
    assert expected.issubset(set(DEVICES.keys()))


def test_qubit_limits_match_devices():
    # Every QPU/simulator in DEVICES should have a qubit limit.
    for name in DEVICES:
        assert name in QUBIT_LIMITS, f"missing qubit limit for {name}"
        assert QUBIT_LIMITS[name] > 0


def test_arns_well_formed():
    for name, arn in DEVICES.items():
        assert arn.startswith("arn:aws:braket:"), f"{name} ARN malformed: {arn}"


def test_recommended_keys():
    assert {"small_grid", "large_grid", "dev"}.issubset(RECOMMENDED.keys())


def test_get_device_local_returns_simulator():
    dev = get_device("local")
    # LocalSimulator from braket.devices
    assert dev is not None
    assert dev.__class__.__name__ == "LocalSimulator"


def test_get_device_unknown_raises():
    with pytest.raises(ValueError, match="Unknown device"):
        get_device("not_a_real_device")
