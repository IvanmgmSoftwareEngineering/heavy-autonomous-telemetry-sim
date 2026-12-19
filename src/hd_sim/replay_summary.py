from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ReplaySummary:
    total_ticks: int
    exit_odd_ticks: int
    mrc_active_ticks: int
    first_exit_odd_t_s: float | None
    first_mrc_t_s: float | None
    max_stopping_distance_m: float
    reasons_counts: dict[str, int]


def summarize_jsonl(path: Path) -> ReplaySummary:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    total_ticks = len(lines)
    exit_odd_ticks = 0
    mrc_active_ticks = 0
    first_exit_t: float | None = None
    first_mrc_t: float | None = None
    max_stop = 0.0
    reasons_counts: dict[str, int] = {}

    for line in lines:
        rec = json.loads(line)
        t_s = float(rec.get("timestamp_s", 0.0))
        odd_status = rec.get("odd_status")
        extra = rec.get("extra") or {}
        mrc_active = bool(extra.get("mrc_active", False))

        if odd_status == "EXIT_ODD":
            exit_odd_ticks += 1
            if first_exit_t is None:
                first_exit_t = t_s
        if mrc_active:
            mrc_active_ticks += 1
            if first_mrc_t is None:
                first_mrc_t = t_s

        stop_val = rec.get("stopping_distance_m")
        if isinstance(stop_val, (int, float)) and stop_val > max_stop:
            max_stop = float(stop_val)

        for r in extra.get("reasons") or []:
            reasons_counts[r] = reasons_counts.get(r, 0) + 1

    return ReplaySummary(
        total_ticks=total_ticks,
        exit_odd_ticks=exit_odd_ticks,
        mrc_active_ticks=mrc_active_ticks,
        first_exit_odd_t_s=first_exit_t,
        first_mrc_t_s=first_mrc_t,
        max_stopping_distance_m=max_stop,
        reasons_counts=reasons_counts,
    )
