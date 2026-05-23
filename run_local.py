"""Run weather station optimization on local simulator."""

from quantum_weather.devices import get_device
from quantum_weather.encoding import Station, build_grid, build_qaoa_circuit, decode_results

# Ohio weather grid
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

SHOTS = 1000
LAYERS = 2


def main():
    grid = build_grid(OHIO_STATIONS)
    circuit = build_qaoa_circuit(grid, layers=LAYERS)

    print(f"⚛️  Quantum Weather — Local Simulator")
    print(f"   {grid.n} stations • {len(grid.edges)} conflict edges • {LAYERS} QAOA layers")
    print(f"   Shots: {SHOTS}")
    print()

    device = get_device("local")
    task = device.run(circuit, shots=SHOTS)
    result = task.result()
    counts = result.measurement_counts

    decoded = decode_results(grid, counts)

    print(f"🎯 Optimal Station Placement:")
    print(f"   Selected: {decoded['selected_stations']}")
    print(f"   Score: {decoded['best_score']}")
    print()
    print("   Ranked by QPU score:")
    for sid, score in list(decoded["scores"].items())[:8]:
        marker = "✅" if sid in decoded["selected_stations"] else "  "
        print(f"     {marker} {sid:20s} {score:.4f}")


if __name__ == "__main__":
    main()
