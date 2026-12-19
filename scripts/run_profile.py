from __future__ import annotations

import argparse
from pathlib import Path

from hd_sim.mission_runner import MissionSafetyRunner, TickInput
from hd_sim.odd_monitor import CorridorConditions
from hd_sim.profile_loader import load_profile
from hd_sim.tachograph_guard import DutyWindowState
from hd_sim.vehicle_model import HeavyVehicleState


def run_profile_to_jsonl(profile_path: Path, output_jsonl: Path) -> Path:
    profile = load_profile(profile_path)
    runner = MissionSafetyRunner(
        exit_dwell_ticks=profile.exit_dwell_ticks,
        recovery_dwell_ticks=profile.recovery_dwell_ticks,
    )

    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    if output_jsonl.exists():
        output_jsonl.unlink()

    for point in profile.timeline:
        grade_pct = float(point["grade_pct"])
        tick = TickInput(
            timestamp_s=float(point["t_s"]),
            vehicle_id=profile.vehicle_id,
            vehicle=HeavyVehicleState(
                mass_kg=float(profile.mass_kg),
                speed_mps=float(point["speed_mps"]),
                grade_pct=grade_pct,
                decel_mps2=float(profile.decel_mps2),
            ),
            corridor=CorridorConditions(
                friction_coeff=float(point["mu"]),
                visibility_m=float(point["vis_m"]),
                grade_pct=grade_pct,
                comms_latency_ms=float(point["latency_ms"]),
            ),
            duty=DutyWindowState(
                remaining_driving_min=float(point["rem_min"]),
                minutes_to_next_safe_parking=float(point["park_min"]),
                required_segment_min=float(point.get("required_segment_min", 90.0)),
            ),
            extra={"profile": profile.profile_name},
        )
        runner.step(tick, log_path=output_jsonl)

    return output_jsonl


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a HD simulation profile into a JSONL log.")
    parser.add_argument("profile", type=Path, help="Path to profile JSON (e.g. profiles/alpine_descent.json)")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("runs/alpine_descent.jsonl"),
        help="Output JSONL log path",
    )
    args = parser.parse_args()
    run_profile_to_jsonl(args.profile, args.output)


if __name__ == "__main__":
    main()
