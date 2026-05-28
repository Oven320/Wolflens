import json
import subprocess
import sys
from pathlib import Path


def test_eval_runner_outputs_summary(tmp_path: Path) -> None:
    out = tmp_path / "eval.json"
    subprocess.run(
        [sys.executable, "scripts/evaluate_cases.py", "--out", str(out)],
        check=True,
        cwd=Path(__file__).resolve().parents[1],
    )
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["num_cases"] >= 5
    assert data["accuracy"] >= 0.5
