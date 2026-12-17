"""Check the development panel against the frozen RDKit scoring evidence."""

import hashlib
import json
from pathlib import Path

import pytest

from verifier_grounded_benchmark import load_track

PANEL = Path(__file__).parent / "fixtures/open_generation_rdkit_regression_answers.jsonl"


def test_rdkit_regression_panel():
    track = load_track("open_generation_rdkit")
    evidence = json.loads(PANEL.with_suffix(".provenance.json").read_text())
    controls = PANEL.with_name("rdkit_low_score_regression_answers.jsonl")
    for path, key in [(PANEL, "primary"), (controls, "low_score_controls")]:
        lines = path.read_bytes().splitlines()
        answers = [json.loads(line) for line in lines]
        expected = sorted(track.tasks_by_id)
        assert len(expected) == 10
        assert [a["task_id"] for a in answers] == (
            expected if path == PANEL else expected[-2:]
        )
        rows = track.evaluate_answers(answers)["rows"]
        for line, row, record in zip(lines, rows, evidence[key], strict=True):
            assert hashlib.sha256(line).hexdigest() == record["sha256"]
            assert row["task_id"] == record["task_id"]
            assert row["status"] == "scored"
            assert (row["score"] >= 0.6) == (path == PANEL)
            assert row["score"] == pytest.approx(record["scores"][0])
