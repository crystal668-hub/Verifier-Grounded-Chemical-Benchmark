"""Run the complete development xTB panel through the installed verifier."""

import argparse
import hashlib
import json
import math
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path

from verifier_grounded_benchmark import load_track

FIXTURE = (
    Path(__file__).resolve().parents[2]
    / "tests/fixtures/open_generation_xtb_regression_answers.jsonl"
)
MIN_SCORE = 0.6


def validate(answers, expected):
    counts = Counter(a["task_id"] for a in answers)
    missing = sorted(set(expected) - counts.keys())
    unknown = sorted(counts.keys() - set(expected))
    duplicates = sorted(k for k, n in counts.items() if n > 1)
    if len(expected) != 20 or missing or unknown or duplicates:
        raise ValueError(f"tasks={len(expected)} {missing=} {unknown=} {duplicates=}")


def passed(row):
    score = (row.get("scores") or {}).get("score")
    return (
        row["status"] == "scored"
        and not row.get("failure_type")
        and type(score) in (int, float)
        and math.isfinite(score)
        and MIN_SCORE <= score <= 1
    )


def evaluate(answer, digest, repeat):
    start = time.monotonic()
    row = dict(
        task_id=answer["task_id"],
        candidate_sha256=digest,
        repeat=repeat,
        started=datetime.now(UTC).isoformat(),
    )
    try:
        result = load_track("open_generation_xtb").evaluate_one(answer)
        if result["task_id"] != answer["task_id"]:
            raise ValueError("result task mismatch")
        for key in (
            "status",
            "failure_type",
            "message",
            "scores",
            "properties",
            "versions",
        ):
            row[key] = result.get(key)
    except Exception as exc:
        row.update(status="error", failure_type=type(exc).__name__, message=str(exc))
    row["seconds"] = time.monotonic() - start
    row["passed"] = passed(row)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answers", type=Path, default=FIXTURE)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if min(args.repeats, args.workers) < 1:
        parser.error("repeats and workers must be positive")
    lines = args.answers.read_bytes().splitlines()
    answers = [json.loads(line) for line in lines]
    try:
        validate(answers, load_track("open_generation_xtb").tasks_by_id)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    energies = []
    successes = 0
    with args.output.open("x") as output, ProcessPoolExecutor(args.workers) as pool:
        jobs = [
            pool.submit(evaluate, answer, hashlib.sha256(line).hexdigest(), repeat)
            for answer, line in reversed(list(zip(answers, lines, strict=True)))
            for repeat in range(1, args.repeats + 1)
        ]
        for job in as_completed(jobs):
            row = job.result()
            print(json.dumps(row, allow_nan=False), file=output, flush=True)
            successes += row["passed"]
            if (
                row["passed"]
                and row["task_id"] == "xtb_020_pyrene_substituent_energy_min"
            ):
                energies.append(row["properties"]["total_energy"])
            print(
                row["task_id"],
                row["repeat"],
                row["passed"],
                row["failure_type"],
                flush=True,
            )
    print(f"{successes}/{len(jobs)} passed")
    if len(energies) > 1:
        spec = load_track("open_generation_xtb").verifier_specs_by_id[
            "xtb_pyrene_crest_energy_v1"
        ]
        tolerance = spec["repeatability"]["absolute_tolerance"]
        spread = max(energies) - min(energies)
        print(f"X020 total energy range {spread} Eh, tolerance {tolerance} Eh")
        if not spread <= tolerance:
            return 1
    return int(successes != len(jobs))


if __name__ == "__main__":
    raise SystemExit(main())
