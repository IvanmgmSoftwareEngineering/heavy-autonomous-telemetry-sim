import json
from pathlib import Path

from hd_sim.replay_summary import summarize_jsonl
from scripts.run_profile import run_profile_to_jsonl


def test_run_profile_to_jsonl_smoke(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    profile_path = repo_root / "profiles" / "alpine_descent.json"
    out_jsonl = tmp_path / "alpine_descent.jsonl"

    assert profile_path.is_file(), f"Missing profile file: {profile_path}"

    result_path = run_profile_to_jsonl(profile_path, out_jsonl)

    assert result_path == out_jsonl
    assert out_jsonl.is_file()

    lines = out_jsonl.read_text(encoding="utf-8").splitlines()
    assert len(lines) >= 1

    rows = [json.loads(line) for line in lines]
    assert all("timestamp_s" in row and "odd_status" in row for row in rows)

    summary = summarize_jsonl(out_jsonl)
    assert summary.total_ticks == len(rows)
