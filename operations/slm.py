"""Offline evaluation of declared evidence. No model, source or test execution."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote

ROOT = Path(__file__).resolve().parents[1]
GOV = ROOT / ".governance"
PROFILE = "wellmanifest.slm/policy/v1"
SCHEMA = "wellmanifest.slm/attempt/v1"
HEX = r"[0-9a-f]{64}"
ADDRESS = re.compile(
    r"gitev://source/([^?#]+)\?sha256=(" + HEX + r")#L([1-9][0-9]{0,8})-L([1-9][0-9]{0,8})"
)
MEASURED = {"SINGLE_TARGET", "INPUTS_CURRENT", "WITHIN_BUDGET", "ATTEMPT_BOUNDED"}
LIMITS = {"context", "input", "reserve", "margin", "attempt", "limit"}
FIELDS = {"schema", "uri", "urn", "expected_pin", "observed_pin", "facts"} | LIMITS


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("duplicate key")
    return value


def load(path):
    with path.open("rb") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError("document exceeds 64 KiB")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def rules():
    """Only this narrow, immutable subset of the managed DSL is supported."""
    source = (GOV / "slm.policy").read_bytes()
    if digest(source) != load(GOV / "slm.lock.json")["policy_sha256"]:
        raise ValueError("SLM policy drift")
    parser = GOV / "policy_dsl_check.py"
    pin = load(GOV / "policy-dsl.lock.json")["dependency"]["sourceSha256"]
    if digest(parser.read_bytes()) != pin:
        raise ValueError("managed parser drift")
    import importlib.util

    spec = importlib.util.spec_from_file_location("slm_policy_parser", parser)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    ir = module.parse(source.decode("utf-8"))
    module.validate_ir(ir)
    return predicates(ir)


def predicates(ir):
    doc = ir["document"]
    if (
        ir["schema"] != "wellmanifest.policy/ir/v1"
        or doc["policy"] != PROFILE
        or doc["version"] != 1
        or doc["mode"] != "STRICT"
        or any(ir[k] for k in ("bindings", "assertions", "environment", "states", "transitions"))
    ):
        raise ValueError("unsupported document")
    pairs = {}
    for rule in ir["rules"]:
        name = rule["condition"].get("operand", {}).get("name")
        expected = {"node": "unary", "operator": "NOT", "operand": {"node": "symbol", "name": name}}
        prohibit = [{"kind": "action", "opcode": "ACCEPT", "payload": None, "guard": None}]
        if (
            not name
            or name in pairs
            or rule["type"] != "FORBIDDEN"
            or rule["condition"] != expected
            or rule["forbidden"] != prohibit
            or any(rule[k] for k in ("actions", "next", "assertions"))
        ):
            raise ValueError("unsupported rule")
        pairs[name] = rule["id"]
    if not MEASURED <= pairs.keys() or len(pairs) != 12 or len(set(pairs.values())) != 12:
        raise ValueError("incomplete v1 profile")
    return pairs


def addressed(uri, urn):
    match = ADDRESS.fullmatch(uri)
    if not match or int(match[3]) > int(match[4]):
        return False
    path = unquote(match[1], errors="strict")
    if (
        quote(path) != match[1]
        or "\\" in path
        or ":" in path
        or not path.isprintable()
        or any(p in {"", ".", ".."} for p in path.split("/"))
    ):
        return False
    return urn == "urn:gitev:slice:" + digest(uri.encode())


def evaluate(item, profile):
    if not isinstance(item, dict) or set(item) != FIELDS or item["schema"] != SCHEMA:
        raise ValueError("invalid attempt fields or version")
    facts = item["facts"]
    if (
        not isinstance(facts, dict)
        or set(facts) != profile.keys() - MEASURED
        or any(type(value) is not bool for value in facts.values())
    ):
        raise ValueError("incomplete or non-boolean evidence")
    if any(type(item[k]) is not int or not 1 <= item[k] <= 2**31 - 1 for k in LIMITS):
        raise ValueError("expected positive integer counts")
    if any(not isinstance(item[k], str) for k in ("uri", "urn", "expected_pin", "observed_pin")):
        raise ValueError("invalid address or digest type")
    if any(not re.fullmatch(HEX, item[k]) for k in ("expected_pin", "observed_pin")):
        raise ValueError("invalid pin")
    values = dict(
        facts,
        SINGLE_TARGET=addressed(item["uri"], item["urn"]),
        INPUTS_CURRENT=item["expected_pin"] == item["observed_pin"],
        WITHIN_BUDGET=item["input"] + item["reserve"] + item["margin"] <= item["context"],
        ATTEMPT_BOUNDED=item["attempt"] <= item["limit"],
    )
    blockers = [code for name, code in profile.items() if not values[name]]
    return {
        "assessment": "BLOCKED" if blockers else "REVIEW",
        "blockers": blockers,
        "authority": "none",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("attempt", type=Path)
    try:
        result = evaluate(load(parser.parse_args().attempt), rules())
    except (OSError, KeyError, ValueError, RecursionError, TypeError):
        print('{"assessment":"INVALID","authority":"none"}')
        return 2
    print(json.dumps(result, sort_keys=True))
    return int(bool(result["blockers"]))


if __name__ == "__main__":
    sys.exit(main())
