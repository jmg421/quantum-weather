"""Poll QPU job status and decode results."""

import json
from pathlib import Path
from quantum_weather.encoding import Station, build_grid, decode_results

JOBS_DIR = Path(__file__).parent / ".jobs"

# Must match submit_qpu.py
from submit_qpu import OHIO_STATIONS


def poll():
    """Check all pending jobs and decode completed ones."""
    if not JOBS_DIR.exists():
        print("No jobs submitted yet.")
        return

    from braket.aws import AwsQuantumTask

    jobs = sorted(JOBS_DIR.glob("*.json"))
    print(f"📋 {len(jobs)} job(s) found\n")

    for job_file in jobs:
        meta = json.loads(job_file.read_text())
        task = AwsQuantumTask(arn=meta["task_id"])
        state = task.state()
        print(f"  {meta['task_id'].split('/')[-1][:8]}... [{state}]")

        if state == "COMPLETED":
            result = task.result()
            counts = result.measurement_counts
            grid = build_grid(OHIO_STATIONS)
            decoded = decode_results(grid, counts)

            print(f"    ✅ {len(counts)} unique bitstrings")
            print(f"    Best score: {decoded['best_score']}")
            print(f"    Selected: {decoded['selected_stations']}")

            out = {**meta, "state": state, "results": decoded,
                   "measurement_counts": dict(counts)}
            results_file = job_file.with_suffix(".results.json")
            results_file.write_text(json.dumps(out, indent=2))
            print(f"    💾 Saved to {results_file.name}")

        elif state == "FAILED":
            print(f"    ❌ Task failed")

    print()


if __name__ == "__main__":
    poll()
