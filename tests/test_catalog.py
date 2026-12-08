import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "build_catalog.py"


class CatalogBuildTests(unittest.TestCase):
    def setUp(self):
        subprocess.run([sys.executable, str(SCRIPT), "--check"], cwd=ROOT, check=True)

    def test_catalog_hashes_exact_versioned_markdown_bytes(self):
        catalog = json.loads((ROOT / "official_assistants/catalog.json").read_text())
        self.assertEqual(catalog["schemaVersion"], 1)
        self.assertEqual(len(catalog["assistants"]), 2)
        source_by_id = {
            "stroom.homework-tutor": ROOT / "resources/HomeworkPrompt/v1.1.1",
            "stroom.shige-guide": ROOT / "resources/ShiGePrompt/v1.1.1",
        }
        for assistant in catalog["assistants"]:
            path = ROOT / "official_assistants" / assistant["file"]
            self.assertEqual(
                assistant["sha256"], hashlib.sha256(path.read_bytes()).hexdigest()
            )
            content = path.read_bytes()
            header_end = content.index(b"\n---\n") + len(b"\n---\n")
            self.assertTrue(content.startswith(b"---\nschemaVersion: 1\n"))
            self.assertEqual(content[header_end:], source_by_id[assistant["id"]].read_bytes())

    def test_catalog_ids_are_stable_and_versions_are_semantic(self):
        catalog = json.loads((ROOT / "official_assistants/catalog.json").read_text())
        self.assertEqual(
            {item["id"] for item in catalog["assistants"]},
            {"stroom.homework-tutor", "stroom.shige-guide"},
        )
        for item in catalog["assistants"]:
            self.assertRegex(item["version"], r"^\d+\.\d+\.\d+$")


if __name__ == "__main__":
    unittest.main()
