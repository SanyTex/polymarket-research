# scripts/run_pipeline.py

from src.prepare.run_prepare import run_prepare
from src.snapshot.snapshot_writer import run_snapshot
from src.track_b.anomaly_detector import run_event_detection
from src.outcomes.outcome_tracker import run_outcome_tracking


def run_ingest():
    print("INGEST stage (placeholder)")
    # später echte ingest pipeline


def main():
    print("PIPELINE START")

    print("\n--- INGEST ---")
    run_ingest()

    print("\n--- PREPARE ---")
    run_prepare()

    print("\n--- SNAPSHOT ---")
    run_snapshot()

    print("\n--- EVENT DETECTION (TRACK B) ---")
    run_event_detection()

    print("\n--- OUTCOME TRACKING ---")
    run_outcome_tracking()

    print("\nPIPELINE DONE")


if __name__ == "__main__":
    main()