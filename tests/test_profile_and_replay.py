import json
from pathlib import Path
import pytest

from hd_sim.profile_loader import load_profile
from hd_sim.replay_summary import summarize_jsonl


def test_load_profile_rejects_non_positive_mass(tmp_path: Path) -> None:
    p = tmp_path / "bad.json"
    p.write_text(
        json.dumps(
            {
                "mass_kg": 0,
                "decel_mps2": 3.5,
                "timeline": [
                    {
                        "t_s": 0,
                        "mu": 0.7,
                        "vis_m": 200,
                        "grade_pct": 0,
                        "latency_ms": 50,
                        "rem_min": 120,
                        "park_min": 20,
                        "speed_mps": 15,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="mass_kg"):
        load_profile(p)


def test_summarize_jsonl_detects_first_exit_and_reasons(tmp_path: Path) -> None:
    log = tmp_path / "run.jsonl"
    rows = [
        {
            "timestamp_s": 0.0,
            "odd_status": "NOMINAL",
            "stopping_distance_m": 40.0,
            "extra": {"mrc_active": False, "reasons": []},
        },
        {
            "timestamp_s": 2.0,
            "odd_status": "EXIT_ODD",
            "stopping_distance_m": 115.5,
            "extra": {"mrc_active": True, "reasons": ["low_friction"]},
        },
    ]
    log.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    summary = summarize_jsonl(log)
    assert summary.total_ticks == 2
    assert summary.exit_odd_ticks == 1
    assert summary.first_exit_odd_t_s == 2.0
    assert summary.first_mrc_t_s == 2.0
    assert summary.max_stopping_distance_m == 115.5
    assert summary.reasons_counts == {"low_friction": 1}


def test_alpine_descent_profile_passes_validation() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    profile_path = repo_root / "profiles" / "alpine_descent.json"

    assert profile_path.is_file(), f"Missing profile file: {profile_path}"

    profile = load_profile(profile_path)

    assert profile.profile_name == "alpine_descent"
    assert profile.vehicle_id
    assert profile.mass_kg > 0.0
    assert profile.decel_mps2 > 0.0
    assert profile.exit_dwell_ticks >= 1
    assert profile.recovery_dwell_ticks >= 1
    assert len(profile.timeline) >= 1
