"""Regression checks for the approved first harness adoption."""
from __future__ import annotations

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def _setting(section: str, key: str) -> str:
    current = ""
    for line in (ROOT / ".sober/updates.toml").read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            current = stripped[1:-1]
        elif current == section and "=" in stripped:
            name, value = stripped.split("=", 1)
            if name.strip() == key:
                return value.strip()
    raise AssertionError("missing setting %s.%s" % (section, key))


class AdoptionConfigTests(unittest.TestCase):
    def test_project_authority_and_production_effects_remain_scoped(self):
        manifest = json.loads((ROOT / ".personal-dev-harness.json").read_text(encoding="utf-8"))

        self.assertEqual(manifest["project"]["authority"], "owner")
        self.assertEqual(_setting("policy", "enabled"), "true")
        self.assertEqual(_setting("policy", "auto_merge_risks"), "[]")
        self.assertEqual(_setting("policy", "auto_deploy_risks"), "[]")
        self.assertEqual(_setting("deployment", "production_enabled"), "false")

    def test_host_tools_and_canonical_pr_gate_are_declared(self):
        self.assertEqual(_setting("adapters", "system_packages"), '"host-tools"')
        self.assertEqual(_setting("gates.preflight", "commands"), '["python3 -m unittest tests.test_adoption_config -v"]')
        self.assertEqual(_setting("gates", "commands"), '["python3 -m unittest discover -s tests -t . -v"]')
        self.assertEqual(_setting("gates.pr", "merge"), '["gh", "pr", "merge", "{pr}", "--squash"]')
        self.assertEqual(_setting("gates.review", "mem"), '"1024M"')


if __name__ == "__main__":
    unittest.main()
