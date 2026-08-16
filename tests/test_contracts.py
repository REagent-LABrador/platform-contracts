from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate import validate_path  # noqa: E402


class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with (ROOT / "schemas" / "interpretability.schema.json").open() as handle:
            cls.interpretability_schema = json.load(handle)
        with (ROOT / "schemas" / "indication-thesis.schema.json").open() as handle:
            cls.thesis_schema = json.load(handle)
        cls.validator = Draft202012Validator(cls.interpretability_schema)

    def test_schemas_are_valid_draft_2020_12(self) -> None:
        Draft202012Validator.check_schema(self.interpretability_schema)
        Draft202012Validator.check_schema(self.thesis_schema)

    def test_all_five_current_producers_conform(self) -> None:
        fixtures = sorted((ROOT / "fixtures" / "interpretability").glob("*.json"))
        self.assertEqual(5, len(fixtures))
        for fixture in fixtures:
            with self.subTest(fixture=fixture.name):
                self.assertEqual([], validate_path(fixture, self.validator))

    def test_missing_required_section_fails(self) -> None:
        fixture = ROOT / "fixtures" / "interpretability" / "clinical-simulation.json"
        document = json.loads(fixture.read_text())
        document.pop("lineage")
        errors = list(self.validator.iter_errors(document))
        self.assertTrue(any("lineage" in error.message for error in errors))


if __name__ == "__main__":
    unittest.main()
