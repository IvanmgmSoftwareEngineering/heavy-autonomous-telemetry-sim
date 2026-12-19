from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class LoadedProfile:
    profile_name: str
    vehicle_id: str
    mass_kg: float
    decel_mps2: float
    exit_dwell_ticks: int
    recovery_dwell_ticks: int
    timeline: list[dict[str, float]]


def _require_finite_number(raw: dict[str, Any], key: str, ctx: str) -> float:
    if key not in raw:
        raise ValueError(f"Missing required field '{key}' in {ctx}.")
    val = raw[key]
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"Field '{key}' in {ctx} must be numeric.")
    num = float(val)
    if not math.isfinite(num):
        raise ValueError(f"Field '{key}' in {ctx} must be finite.")
    return num


def load_profile(path: Path) -> LoadedProfile:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Profile root must be a JSON object.")

    profile_name = str(data.get("profile_name") or path.stem)
    vehicle_id = str(data.get("vehicle_id") or "TRK-UNKNOWN")

    mass_kg = _require_finite_number(data, "mass_kg", "profile")
    decel_mps2 = _require_finite_number(data, "decel_mps2", "profile")
    if mass_kg <= 0.0:
        raise ValueError("mass_kg must be > 0.")
    if decel_mps2 <= 0.0:
        raise ValueError("decel_mps2 must be > 0.")

    exit_dwell = int(data.get("exit_dwell_ticks", 2))
    recovery_dwell = int(data.get("recovery_dwell_ticks", 3))
    if exit_dwell < 1 or recovery_dwell < 1:
        raise ValueError("Dwell ticks must be >= 1.")

    raw_timeline = data.get("timeline")
    if not isinstance(raw_timeline, list) or not raw_timeline:
        raise ValueError("Profile 'timeline' must be a non-empty list.")

    timeline: list[dict[str, float]] = []
    required_keys = ("t_s", "mu", "vis_m", "grade_pct", "latency_ms", "rem_min", "park_min", "speed_mps")
    for idx, step in enumerate(raw_timeline):
        if not isinstance(step, dict):
            raise ValueError(f"timeline[{idx}] must be an object.")
        parsed = {k: _require_finite_number(step, k, f"timeline[{idx}]") for k in required_keys}
        if parsed["speed_mps"] < 0.0:
            raise ValueError(f"timeline[{idx}].speed_mps must be >= 0.")
        if not (0.0 <= parsed["mu"] <= 1.5):
            raise ValueError(f"timeline[{idx}].mu out of plausible range.")
        timeline.append(parsed)

    return LoadedProfile(
        profile_name=profile_name,
        vehicle_id=vehicle_id,
        mass_kg=mass_kg,
        decel_mps2=decel_mps2,
        exit_dwell_ticks=exit_dwell,
        recovery_dwell_ticks=recovery_dwell,
        timeline=timeline,
    )
