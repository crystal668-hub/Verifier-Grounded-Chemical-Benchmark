import hashlib
import json

import pytest

from scripts.validation.check_xtb_full_regression import (
    FIXTURE,
    evaluate,
    passed,
    validate,
)
from verifier_grounded_benchmark import load_track


def test_panel_and_provenance():
    lines = FIXTURE.read_bytes().splitlines()
    answers = [json.loads(line) for line in lines]
    tasks = load_track("open_generation_xtb").tasks_by_id
    validate(answers, tasks)
    assert [a["task_id"] for a in answers] == sorted(tasks)
    manifest = json.loads(FIXTURE.with_suffix(".provenance.json").read_text())
    for answer, line, entry in zip(answers, lines, manifest, strict=True):
        assert entry["task_id"] == answer["task_id"]
        assert entry["candidate_sha256"] == hashlib.sha256(line).hexdigest()


@pytest.mark.parametrize("problem", ["missing", "duplicates", "unknown", "tasks"])
def test_incomplete_panel(problem):
    tasks = list(load_track("open_generation_xtb").tasks_by_id)
    answers = [{"task_id": t} for t in tasks]
    if problem == "missing":
        answers.pop()
    elif problem == "duplicates":
        answers.append(answers[0])
    elif problem == "unknown":
        answers.append({"task_id": "unknown"})
    else:
        tasks.pop()
        answers.pop()
    with pytest.raises(ValueError, match=problem + "="):
        validate(answers, tasks)


def test_real_parse_failure_is_not_a_pass():
    row = evaluate({"task_id": "xtb_001_gap_window", "response": "invalid"}, "", 1)
    assert not row["passed"]
    assert row["failure_type"]


@pytest.mark.parametrize("score", [0.599999, float("nan"), None, True])
def test_score_threshold_and_errors(score):
    assert not passed({"status": "scored", "scores": {"score": score}})
    assert passed({"status": "scored", "scores": {"score": 0.6}})
    assert not passed({"status": "error", "scores": {"score": 1}})


def test_supplementary_evidence_matches_fixture_and_linear_goals():
    import math

    import yaml

    root = FIXTURE.parents[2]
    evidence = json.loads(
        (
            root / "docs/research/2026-12-17-xtb-full-regression-validation.json"
        ).read_text()
    )
    profiles = yaml.safe_load(
        (
            root
            / "src/verifier_grounded_benchmark/task/packs/open_generation_xtb/scoring.yaml"
        ).read_text()
    )["scoring_profiles"]
    inputs = {
        json.loads(line)["task_id"]: hashlib.sha256(line).hexdigest()
        for line in FIXTURE.read_bytes().splitlines()
    }
    rows = evidence["runs"]
    assert len(rows) == 60
    assert {(row["task_id"], row["repeat"]) for row in rows} == {
        (task, repeat) for task in inputs for repeat in (1, 2, 3)
    }
    for row in rows:
        assert row["candidate_sha256"] == inputs[row["task_id"]]
        assert row["passed"] and passed(row)
        scores = row["scores"]
        assert all(
            scores[k] == 1 for k in ("domain_gate", "validity_gate", "identity_gate")
        )
        main, quality = [], []
        for item in scores["constraint_scores"]:
            profile = profiles[item["scoring_profile"]]
            value = row["properties"][profile["property"]]
            assert value == item["value"]
            if profile["type"] == "window":
                bounds, decay = profile["full_score"], profile["decay"]
                loss = max(
                    0,
                    (bounds["min"] - value) / decay["lower_width"],
                    (value - bounds["max"]) / decay["upper_width"],
                )
                expected = max(0, 1 - loss)
            else:
                zero = profile["zero_score_anchor"]
                expected = min(
                    1, max(0, (value - zero) / (profile["full_score_target"] - zero))
                )
            assert item["score"] == pytest.approx(expected, abs=1e-12)
            (main if item["role"] == "main" else quality).append(expected)
        assert scores["geometry_quality_score"] == pytest.approx(
            min(quality, default=1), abs=1e-12
        )
        aggregate = math.prod(main) ** (1 / len(main)) * min(quality, default=1)
        assert scores["score"] == pytest.approx(aggregate, abs=1e-12)
