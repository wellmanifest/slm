"""Regression cases for each predicate and for malformed controller input."""

import copy
import unittest
from pathlib import Path
from unittest import mock

import slm


class Attempts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = slm.rules()
        cls.sample = slm.load(Path(__file__).with_name("example.json"))

    def setUp(self):
        self.item = copy.deepcopy(self.sample)
        self.item["facts"].update(BEHAVIOR_VERIFIED=True, INTEGRATION_VERIFIED=True)

    def test_incomplete_example(self):
        self.assertEqual(
            slm.evaluate(self.sample, self.rules)["blockers"], ["SLM-TEST-009", "SLM-JOIN-012"]
        )

    def test_boundary_is_only_a_review(self):
        self.item.update(input=3264, attempt=2)
        self.assertEqual(
            slm.evaluate(self.item, self.rules),
            {"assessment": "REVIEW", "authority": "none", "blockers": []},
        )

    def test_independent_rejections(self):
        changes = {
            "SINGLE_TARGET": {"urn": "urn:gitev:slice:" + "a" * 64},
            "INPUTS_CURRENT": {"observed_pin": "0" * 64},
            "WITHIN_BUDGET": {"input": 3265},
            "ATTEMPT_BOUNDED": {"attempt": 3},
        }
        self.assertEqual(len(self.rules), 12)
        for key, code in self.rules.items():
            with self.subTest(key=key):
                item = copy.deepcopy(self.item)
                if key in changes:
                    item.update(changes[key])
                else:
                    item["facts"][key] = False
                self.assertEqual(
                    slm.evaluate(item, self.rules),
                    {"assessment": "BLOCKED", "authority": "none", "blockers": [code]},
                )

    def test_invalid_facts(self):
        for extra in (
            {"SINGLE_TARGET": True},
            {"HINTS_VERIFIED": 1},
            {"CONTEXT_MINIMIZED": "false"},
            {"response": "raw"},
        ):
            with self.subTest(keys=list(extra)), self.assertRaises(ValueError):
                slm.evaluate(dict(self.item, facts=self.item["facts"] | extra), self.rules)
        del self.item["facts"]["EVIDENCE_SAFE"]
        with self.assertRaises(ValueError):
            slm.evaluate(self.item, self.rules)

    def test_invalid_envelope(self):
        for field, value in [
            ("schema", "v2"),
            ("authority", True),
            ("expected_pin", "secret"),
            ("context", True),
            ("input", 1.5),
            ("attempt", 0),
            ("margin", -1),
        ]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                slm.evaluate(self.item | {field: value}, self.rules)

    def test_duplicate_or_oversize(self):
        for raw in (b'{"limit":1,"limit":2}', b" " * 65536 + b"{}"):
            path = mock.Mock()
            path.open = mock.mock_open(read_data=raw)
            with self.assertRaises(ValueError):
                slm.load(path)

    def test_unsafe_or_ambiguous_path_even_with_matching_hash(self):
        for path in ["../key", "/secret", "a//b", "a/%2E%2E/b", "sub%5Cdir", "a%00b", "c%3A/foo"]:
            uri = self.item["uri"].replace("src/query.py", path)
            with self.subTest(path=path):
                self.assertFalse(slm.addressed(uri, "urn:gitev:slice:" + slm.digest(uri.encode())))

    def test_bad_line_range(self):
        for lines in ("L2-L1", "L0-L1", "L1", "L1-L02", "L2-L3#L7-L9"):
            uri = self.item["uri"].replace("L1-L2", lines)
            self.assertFalse(slm.addressed(uri, "urn:gitev:slice:" + slm.digest(uri.encode())))

    def test_malformed_input_never_echoes_the_payload(self):
        import io

        with (
            mock.patch("sys.argv", ["slm.py", "sample"]),
            mock.patch.object(slm, "load", return_value={"prompt": "must-not-echo"}),
            mock.patch.object(slm, "rules", return_value=self.rules),
            mock.patch("sys.stdout", new_callable=io.StringIO) as out,
        ):
            self.assertEqual(slm.main(), 2)
            self.assertEqual(out.getvalue().strip(), '{"assessment":"INVALID","authority":"none"}')

    def test_changed_dsl_not_processed(self):
        with (
            mock.patch.object(slm, "load", return_value={"policy_sha256": "0" * 64}),
            self.assertRaisesRegex(ValueError, "policy drift"),
        ):
            slm.rules()

    def test_unknown_dsl_shape(self):
        with self.assertRaises(ValueError):
            slm.predicates({"document": {}, "schema": "unknown"})
