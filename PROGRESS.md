# Quantum Weather — Progress Notes

**Date:** 2026-05-23
**Status:** Parked — repo scaffolded, local sim verified, API sourced

## What's Done

- Repo created at `~/repos/quantum-weather`
- QAOA/MIS encoding: candidate weather stations → qubits, coverage overlaps → conflict edges
- Devices: IQM Garnet (20Q gate-model), QuEra Aquila (256Q analog MIS), local simulator
- Local simulator run verified: 15 Ohio stations, 17 conflict edges, selects 9 optimal placements
- `submit_qpu.py` / `poll_jobs.py` ready for real hardware (~$0.45/run on Garnet)
- Git initialized with initial commit

## Data Source — Open-Meteo API

**No API key needed. Free. Global. No rate limit issues.**

```
https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m,precipitation,precipitation_probability,wind_speed_10m,wind_gusts_10m&daily=precipitation_sum,precipitation_probability_max&timezone=America/Toronto
```

- Hourly: temp, precip (mm), precip probability (%), wind speed, gusts
- Daily: precip sum, max probability
- Historical data also available (different endpoint)
- Tested live for La Salette, ON (42.82, -80.50) — confirmed working

Other free options:
- **NWS (api.weather.gov)** — US only, no key
- **OpenWeatherMap** — 1000 calls/day free, key required
- **NOAA CDO** — historical station data, free key

## What's NOT Sorted

- **The "why"** — current implementation is a station placement optimizer (combinatorial). Classical solvers beat QPU at this scale. Need a real use case where QPU adds value, or accept it as a portfolio/demo piece.
- Possible pivots discussed:
  - Cook schedule optimizer using hourly weather windows (for BBQ comp days)
  - Emergency resource positioning given live forecast
  - Route optimization through weather hazards
  - Sensor placement maximizing information gain under atmospheric uncertainty
- No live weather data integration yet (API confirmed working but not wired into the QAOA pipeline)

## Files

```
quantum-weather/
├── .gitignore
├── README.md
├── pyproject.toml
├── run_local.py              ← verified working
├── submit_qpu.py            ← ready for IQM Garnet
├── poll_jobs.py
└── quantum_weather/
    ├── __init__.py
    ├── devices.py            ← Braket device catalog
    └── encoding.py           ← Station → QAOA circuit + decoder
```

## Resume Plan

1. Decide use case (demo vs. genuinely useful tool)
2. Wire Open-Meteo API into the pipeline (feed live weather into node weights)
3. Run on real QPU if desired
