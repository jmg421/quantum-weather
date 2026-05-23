"""Submit weather station optimization to IQM Garnet QPU."""

import json
import time
from pathlib import Path
from quantum_weather.devices import get_device, DEVICES
from quantum_weather.encoding import Station, build_grid, build_qaoa_circuit

S3_BUCKET = "amazon-braket-quantum-weather"
S3_PREFIX = "results"
JOBS_DIR = Path(__file__).parent / ".jobs"

# Example: Ohio weather monitoring grid (15 candidate stations)
OHIO_STATIONS = [
    Station("columbus_north", 40.05, -82.99, 45, 0.95),
    Station("columbus_south", 39.90, -82.98, 40, 0.85),
    Station("dayton", 39.76, -84.19, 50, 0.80),
    Station("cincinnati", 39.10, -84.51, 55, 0.90),
    Station("cleveland", 41.50, -81.69, 55, 0.95),
    Station("akron", 41.08, -81.52, 40, 0.70),
    Station("toledo", 41.65, -83.54, 50, 0.75),
    Station("youngstown", 41.10, -80.65, 45, 0.60),
    Station("canton", 40.80, -81.38, 35, 0.55),
    Station("mansfield", 40.76, -82.52, 40, 0.65),
    Station("zanesville", 39.94, -82.01, 45, 0.50),
    Station("chillicothe", 39.33, -82.98, 50, 0.45),
    Station("lima", 40.74, -84.11, 45, 0.55),
    Station("springfield", 39.92, -83.81, 40, 0.60),
    Station("athens", 39.33, -82.10, 50, 0.40),
]


def submit(shots: int = 100, layers: int = 2):
    """Submit QAOA circuit to IQM Garnet."""
    grid = build_grid(OHIO_STATIONS)
    circuit = build_qaoa_circuit(grid, layers=layers)

    print(f"⚛️  Quantum Weather — QPU Submission")
    print(f"   {grid.n} stations • {len(grid.edges)} conflict edges • {layers} QAOA layers")
    print(f"   Device: IQM Garnet (eu-north-1)")
    print(f"   Shots: {shots}")
    print(f"   Estimated cost: ~${shots * 0.00145 + 0.30:.2f}")
    print()

    device = get_device("iqm_garnet")
    task = device.run(
        circuit,
        s3_destination_folder=(S3_BUCKET, S3_PREFIX),
        shots=shots,
    )

    JOBS_DIR.mkdir(exist_ok=True)
    task_uuid = task.id.split("/")[-1]
    meta = {
        "task_id": task.id,
        "device": "iqm_garnet",
        "shots": shots,
        "layers": layers,
        "n_stations": grid.n,
        "n_edges": len(grid.edges),
        "submitted_at": time.time(),
    }
    (JOBS_DIR / f"{task_uuid}.json").write_text(json.dumps(meta, indent=2))

    print(f"📡 Submitted: {task.id}")
    print(f"   Run `python poll_jobs.py` to check status.")
    return task.id


if __name__ == "__main__":
    submit()
