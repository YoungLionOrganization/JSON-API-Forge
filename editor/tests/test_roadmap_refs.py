"""Offline regression tests for the architecture and roadmap contract."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "editor/tests/sync_roadmap_refs.py"
spec = importlib.util.spec_from_file_location("roadmap_refs", SCRIPT)
assert spec is not None and spec.loader is not None
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)

LINK = "[#42](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/42)"
ARCH = f"# Architecture\n\n## 1.0 Parent\n\nContract\n\n### 1.1 Child\n\nAcceptance\n\n**Reported issue:** {LINK}.\n"
ROAD = (
    "[the shared architecture preamble](ARCHITECTURE.md#L1-L1)\n"
    "- [ ] 1.0 Parent — [Architecture L1–L1](ARCHITECTURE.md#L1-L1)\n"
    f"  - [ ] 1.1 Child — {LINK} — [Architecture L1–L1](ARCHITECTURE.md#L1-L1)\n"
    f"| {LINK} | 1.1 |\n"
)


class RoadmapReferenceTests(unittest.TestCase):
    def test_repository_references(self):
        run = subprocess.run([sys.executable, str(SCRIPT), "--check"], capture_output=True, text=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_exact_ranges_and_idempotence(self):
        output, count = sync.synchronize(ARCH, ROAD)
        self.assertEqual(count, 2)
        self.assertIn("ARCHITECTURE.md#L1-L2", output)
        self.assertIn("ARCHITECTURE.md#L3-L5", output)
        self.assertIn("ARCHITECTURE.md#L7-L11", output)
        self.assertEqual(sync.synchronize(ARCH, output), (output, 2))

    def test_invalid_roadmap(self):
        cases = [
            (ROAD.replace("- [ ] 1.0", "- [x] 1.0"), "parent checkbox"),
            (ROAD.replace("1.1 Child", "1.2 Child"), "unknown or duplicate"),
            (ROAD.replace("1.1 Child", "1.1 Wrong title"), "title mismatch"),
            (ROAD + ROAD.splitlines()[2] + "\n", "unknown or duplicate"),
            ("\n".join(ROAD.splitlines()[:2] + ROAD.splitlines()[3:]) + "\n", "missing roadmap IDs"),
            (ROAD.split("\n", 1)[1], "shared architecture preamble"),
            (ROAD.replace(f"| {LINK} | 1.1 |", f"| {LINK} | 1.0 |"), "issue table mappings"),
            (ROAD.replace("- [ ]", "- [x]"), "lacks explicit evidence"),
        ]
        for road, error in cases:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                sync.synchronize(ARCH, road)

    def test_duplicate_architecture_id(self):
        with self.assertRaisesRegex(ValueError, "duplicate architecture ID"):
            sync.synchronize(ARCH + "\n### 1.1 Again\n", ROAD)

    def test_checked_leaf_with_evidence(self):
        arch = ARCH + "\n**Verification evidence:** synthetic test record.\n"
        output, count = sync.synchronize(arch, ROAD.replace("- [ ]", "- [x]"))
        self.assertEqual(count, 2)
        self.assertIn("- [x] 1.1 Child", output)


if __name__ == "__main__":
    unittest.main()
