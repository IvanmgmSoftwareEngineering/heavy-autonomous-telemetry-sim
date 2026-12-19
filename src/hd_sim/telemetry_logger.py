from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class TelemetryEvent:
    timestamp_s: float
    vehicle_id: str
    odd_status: str
    dispatch_decision: str
    stopping_distance_m: float
    extra: dict[str, Any]


def append_telemetry_jsonl(path: Path, event: TelemetryEvent) -> None:
    """Append a single deterministic telemetry record as JSONL for offline replay."""
    # JSONL keeps append-only crash safety and line-level diffs during simulation runs.
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(asdict(event), separators=(",", ":"), sort_keys=True) + "\n")
