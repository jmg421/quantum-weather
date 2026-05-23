"""Braket device catalog for quantum-weather."""

from braket.devices import LocalSimulator

DEVICES = {
    "sv1": "arn:aws:braket:::device/quantum-simulator/amazon/sv1",
    "tn1": "arn:aws:braket:::device/quantum-simulator/amazon/tn1",
    "dm1": "arn:aws:braket:::device/quantum-simulator/amazon/dm1",
    "iqm_garnet": "arn:aws:braket:eu-north-1::device/qpu/iqm/Garnet",
    "quera_aquila": "arn:aws:braket:us-east-1::device/qpu/quera/Aquila",
}

QUBIT_LIMITS = {
    "sv1": 34, "tn1": 50, "dm1": 17,
    "iqm_garnet": 20, "quera_aquila": 256,
}

RECOMMENDED = {
    "small_grid": "iqm_garnet",      # ≤20 stations, gate-model QAOA
    "large_grid": "quera_aquila",    # ≤256 stations, analog MIS
    "dev": "local",
}


def get_device(name: str = "local"):
    """Get a Braket device by name."""
    if name == "local":
        return LocalSimulator()
    from braket.aws import AwsDevice, AwsSession
    import boto3
    arn = DEVICES.get(name)
    if not arn:
        raise ValueError(f"Unknown device: {name}. Available: {list(DEVICES.keys())}")
    if name in ("sv1", "tn1", "dm1"):
        session = AwsSession(boto3.Session(region_name="us-east-1"))
        return AwsDevice(arn, aws_session=session)
    return AwsDevice(arn)
