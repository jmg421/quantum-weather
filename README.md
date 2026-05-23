# Quantum Weather

**QPU-powered weather station placement optimization using QAOA on IQM Garnet / QuEra Aquila via AWS Braket.**

Encodes a weather monitoring grid as a Maximum Independent Set problem: each candidate station location is a qubit, overlapping coverage zones create conflict edges, and the QPU finds the optimal subset of stations that maximizes coverage while respecting budget constraints.

## How It Works

1. **Weather grid** — candidate station locations with coverage radii and terrain weights
2. **Conflict graph** — overlapping coverage = edge (redundant stations penalized)
3. **QAOA circuit** — node weights encode coverage value, edge penalties encode redundancy
4. **QPU execution** — IQM Garnet (20Q gate-model) or QuEra Aquila (256Q analog MIS)
5. **Decode** — best bitstring = optimal station placement

## Quick Start

```bash
pip install -e ".[quantum]"

# Local simulator:
python run_local.py

# Submit to IQM Garnet QPU:
python submit_qpu.py

# Poll results:
python poll_jobs.py
```

## Architecture

```
quantum_weather/
├── devices.py       # Braket device catalog (IQM Garnet, QuEra Aquila, simulators)
├── encoding.py      # Weather grid → QAOA problem (conflict graph + weights)
└── __init__.py

run_local.py         # Local simulator entrypoint
submit_qpu.py       # QPU batch submission
poll_jobs.py        # Check task status + decode results
```
