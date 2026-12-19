import json
import sys
from pathlib import Path

from hd_sim.mission_runner import MissionSafetyRunner, TickInput
from hd_sim.odd_monitor import CorridorConditions
from hd_sim.tachograph_guard import DutyWindowState
from hd_sim.vehicle_model import HeavyVehicleState


def main(profile_path_str: str) -> None:
    profile_path = Path(profile_path_str)
    data = json.loads(profile_path.read_text(encoding="utf-8"))

    output_jsonl = Path("artifacts") / f"{data['profile_name']}.jsonl"
    if output_jsonl.exists():
        output_jsonl.unlink()

    runner = MissionSafetyRunner(
        exit_dwell_ticks=data["exit_dwell_ticks"],
        recovery_dwell_ticks=data["recovery_dwell_ticks"],
    )

    for step in data["timeline"]:
        tick = TickInput(
            timestamp_s=step["t_s"],
            vehicle_id=data["vehicle_id"],
            vehicle=HeavyVehicleState(
                mass_kg=data["mass_kg"],
                speed_mps=step["speed_mps"],
                grade_pct=step["grade_pct"],
                decel_mps2=data["decel_mps2"],
            ),
            corridor=CorridorConditions(
                friction_coeff=step["mu"],
                visibility_m=step["vis_m"],
                grade_pct=step["grade_pct"],
                comms_latency_ms=step["latency_ms"],
            ),
            duty=DutyWindowState(
                remaining_driving_min=step["rem_min"],
                minutes_to_next_safe_parking=step["park_min"],
                required_segment_min=90.0,
            ),
            extra={"profile": data["profile_name"]},
        )
        out = runner.step(tick, log_path=output_jsonl)
        print(
            f"t={step['t_s']:.1f}s odd={out.odd_status.value} "
            f"duty={out.dispatch_decision.value} mrc={out.mrc_active} "
            f"stop={out.stopping_distance_m:.1f}m reasons={out.reasons}"
        )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: PYTHONPATH=src python scenarios/run_profile.py profiles/alpine_descent.json")
    main(sys.argv[1])
