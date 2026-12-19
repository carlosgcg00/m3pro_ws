import copy
from pathlib import Path
import unittest

from validate_architecture import read_json, validate

FIXTURES = Path(__file__).parent / "fixtures"


class ArchitectureModelTests(unittest.TestCase):
    def setUp(self):
        self.model = read_json(FIXTURES / "software_only" / "architecture.json")

    def assert_invalid(self, message):
        errors, _ = validate(self.model)
        self.assertIn(message, " ".join(errors))

    def test_generic_models(self):
        for path in sorted(FIXTURES.glob("*/*.json")):
            with self.subTest(path=path):
                self.assertEqual(validate(read_json(path)), ([], []))

    def test_invalid_structure(self):
        self.model["entities"][0]["profile_ids"] = "default"
        self.assert_invalid("expected array")

    def test_unsupported_version(self):
        self.model["schema_version"] = "9.0"
        self.assert_invalid("expected schema version")

    def test_duplicate_identity(self):
        self.model["entities"].append(copy.deepcopy(self.model["entities"][0]))
        self.assert_invalid("duplicate ID NODE-001")

    def test_unknown_endpoint(self):
        self.model["interfaces"][0]["endpoints"][0]["entity_id"] = "MISSING"
        self.assert_invalid("unknown entities ID MISSING")

    def test_wrong_role(self):
        self.model["interfaces"][0]["endpoints"][0]["role"] = "server"
        self.assert_invalid("role server is invalid for topic")

    def test_profile_incompatibility(self):
        self.model = read_json(FIXTURES / "multi_profile" / "architecture.json")
        self.model["views"][0]["entity_ids"].append("HW")
        self.assert_invalid("HW is outside the selected profiles")

    def test_endpoint_in_wrong_profile(self):
        self.model = read_json(FIXTURES / "multi_profile" / "architecture.json")
        self.model["interfaces"][0]["endpoints"][0]["profile_ids"] = ["hardware"]
        self.assert_invalid("SIM is outside the selected profiles")

    def test_parent_cycle(self):
        self.model["entities"][0]["parent_id"] = "NODE-002"
        self.model["entities"][1]["parent_id"] = "NODE-001"
        self.assert_invalid("Entity parent hierarchy: cycle")

    def test_view_cycle(self):
        self.model["views"][0]["parent_view_id"] = "ROS-01"
        self.assert_invalid("View refinement: cycle")

    def test_evidence(self):
        entity = self.model["entities"][0]
        entity["status"] = "runtime-observed"
        self.assert_invalid("cite evidence or mark proposed/unverified")
        entity["evidence_ids"] = ["UNKNOWN"]
        self.assert_invalid("unknown evidence ID UNKNOWN")

    def test_partial_interface_warns(self):
        self.model["interfaces"][0]["endpoints"] = self.model["interfaces"][0]["endpoints"][:1]
        errors, warnings = validate(self.model)
        self.assertFalse(errors)
        self.assertIn("incomplete roles", warnings[0])

    def test_rename_keeps_identity(self):
        before = read_json(FIXTURES / "update" / "before.json")
        after = read_json(FIXTURES / "update" / "after.json")
        self.assertNotEqual(before["entities"][1]["name"], after["entities"][1]["name"])
        self.assertEqual(before["entities"][1]["id"], after["entities"][1]["id"])
        self.assertEqual(before["views"][0]["id"], after["views"][0]["id"])
