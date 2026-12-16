"""Offline cross-check against independently provisioned Wellmanifest packs."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from slm import GOV, ROOT, digest, evaluate, load, rules

REPORT = ROOT / "docs/analysis/slm-benchmark.report.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_inputs(packs, parser):
    locks = load(GOV / "slm.lock.json")["packs"]
    for name in ("docs", "logs", "report", "policy-dsl"):
        lock = locks["wellmanifest/" + name]
        for path, expected in lock["files"].items():
            f = parser if name == "policy-dsl" else packs / name / path
            require(f.is_file() and digest(f.read_bytes()) == expected, f"drift: {name}/{path}")
    return locks["wellmanifest/docs"]["revision"]


def check_events(packs):
    """Two synthetic observations, kept in memory. Pinned upstream event checker."""
    sys.path.insert(0, str(packs / "logs"))
    from standard.logs_events import calculate_event_hash, validate_event
    from standard.logs_primitives import ContractFailure

    contract = json.loads((packs / "logs/contracts/logs.contract.v0.5.json").read_bytes())
    example = ROOT / "operations/example.json"
    item = load(example)
    result = evaluate(item, rules())
    require(result["blockers"] == ["SLM-TEST-009", "SLM-JOIN-012"], "unexpected example")
    sha = digest(example.read_bytes())
    previous, seen = "0" * 64, {}
    for n, state in enumerate(("observed", "blocked"), 1):
        event = {
            "schema": "wellmanifest.logs/event/v1",
            "eventId": f"event:slm:example:{n}",
            "eventType": f"slm.{state}",
            "sequence": n,
            "stream": "slm",
            "subjectRef": item["urn"],
            "subjectState": state,
            "occurredAt": f"2026-12-16T00:00:0{n}Z",
            "mode": "PLAN",
            "correlationId": "example:slm:1",
            "causationId": None if n == 1 else "event:slm:example:1",
            "outcome": "OBSERVED" if n == 1 else "REJECTED",
            "code": None,
            "severity": "INFO",
            "producer": "service:slm-fixture",
            "source": "slm.example",
            "receiptRef": None,
            "evidence": [{"path": "operations/example.json", "sha256": sha}],
            "inputHash": sha,
            "previousHash": previous,
            "rawOutputIncluded": False,
            "secretMaterialIncluded": False,
        }
        event["eventHash"] = calculate_event_hash(event)
        args = {
            "bundle": contract,
            "catalog": {},
            "root": ROOT,
            "path": "slm.jsonl",
            "stream": "slm",
            "sequence": n,
            "previous_hash": previous,
            "prior_events": seen,
        }
        previous = validate_event(event, **args)
        if n == 2:
            for field, value in (
                ("previousHash", "0" * 64),
                ("rawOutputIncluded", True),
                ("secretMaterialIncluded", True),
                ("prompt", "synthetic"),
            ):
                bad = event | {field: value}
                bad["eventHash"] = calculate_event_hash(bad)
                try:
                    validate_event(bad, **args)
                except ContractFailure:
                    continue
                raise ValueError("invalid log was accepted: " + field)
        seen[event["eventId"]] = event
    return previous


def benchmark(path):
    report = load(REPORT)
    expected = next(e["sha256"] for e in report["evidence"] if e["id"] == "pilot")
    raw = path.read_bytes()
    require(digest(raw) == expected, "pilot digest mismatch")
    rows = json.loads(raw)["runs"]
    require(len(rows) == report["coverage"]["observed"] == 40, "pilot coverage mismatch")
    doc = (ROOT / report["document"]["path"]).read_text(encoding="utf-8")
    keys = sorted({(r["phase"], r["arm"]) for r in rows})
    require(len(keys) == 8, "trial groups")
    for phase, arm in keys:
        samples = [r for r in rows if (r["phase"], r["arm"]) == (phase, arm)]
        require(len(samples) == len({r["symbol"] for r in samples}) == 5, "invalid group")
        passed = sum(r["result"] == "passed" for r in samples)
        tokens = sum(r["input"] for r in samples)
        ms = sum(r["ms"] for r in samples)
        line = f"| {phase} | {arm} | {passed}/5 | {tokens} | {ms} |"
        require(doc.splitlines().count(line) == 1, "table mismatch: " + line)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--packs", required=True, type=Path, help="trusted Wellmanifest checkouts")
    cli.add_argument(
        "--policy-parser", type=Path, help="trusted pinned checker if checkout differs"
    )
    cli.add_argument("--benchmark", type=Path, help="GitEv pilot JSON for optional recomputation")
    args = cli.parse_args()
    packs = args.packs.resolve()
    parser = args.policy_parser or packs / "policy-dsl/tests/policy_dsl_check.py"
    rev = verify_inputs(packs, parser)

    def run(*cmd):
        subprocess.run([sys.executable, "-B", *cmd], check=True, cwd=ROOT)

    run(parser.resolve(), "validate", GOV / "slm.policy")
    print("Synthetic Logs chain", check_events(packs), flush=True)
    run(
        packs / "docs/docs/standard/check.py",
        "--root",
        ROOT,
        "--standard-revision",
        rev,
        "--deliverable",
        "docs/information/slm-protocol.md",
        "--deliverable",
        "docs/analysis/slm-benchmark.md",
    )
    run(packs / "report/operations/conformance.py", REPORT, "--root", ROOT)
    if args.benchmark:
        benchmark(args.benchmark)
        print("Verified 40 recorded responses in 8 groups. No inference executed.")


if __name__ == "__main__":
    main()
