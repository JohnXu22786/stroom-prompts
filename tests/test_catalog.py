import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "build_catalog.py"
CATALOG_PATH = ROOT / "official_assistants/catalog.json"


class CatalogBuildTests(unittest.TestCase):
    def setUp(self):
        subprocess.run([sys.executable, str(SCRIPT), "--check"], cwd=ROOT, check=True)

    def test_catalog_schema_and_entries_are_valid(self):
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        self.assertEqual(set(catalog), {"schemaVersion", "catalogId", "assistants"})
        self.assertEqual(catalog["schemaVersion"], 1)
        self.assertEqual(catalog["catalogId"], "johnxu22786.stroom-prompts")
        self.assertGreater(len(catalog["assistants"]), 0)

        ids = set()
        paths = set()
        for item in catalog["assistants"]:
            self.assertEqual(
                set(item),
                {"id", "name", "description", "emoji", "version", "file", "format", "requiresCapabilities"},
            )
            self.assertRegex(item["id"], r"^[a-z0-9]+(?:[.-][a-z0-9]+)*$")
            self.assertNotIn(item["id"], ids)
            ids.add(item["id"])
            self.assertRegex(item["version"], r"^\d+\.\d+\.\d+$")
            self.assertNotIn("sha256", item)
            self.assertEqual(item["format"], "stroom-markdown-yaml-v1")
            self.assertEqual(item["requiresCapabilities"], ["stroom.assistant.v1"])
            self.assertNotIn(item["file"], paths)
            paths.add(item["file"])

            release = ROOT / "official_assistants" / item["file"]
            self.assertTrue(release.is_file())
            content = release.read_bytes()
            header, body = content.split(b"\n---\n", 1)
            self.assertTrue(header.startswith(b"---\nschemaVersion: 1\n"))
            decoded_header = header.decode("utf-8")
            for field in ("id", "name", "description", "emoji", "version"):
                self.assertIn(f"{field}: {item[field]}", decoded_header)
            self.assertIn("defaultToolNames: []", decoded_header)
            self.assertIn("extensions: {}", decoded_header)
            self.assertTrue(body)

    def test_release_source_versions_and_prompt_bodies_are_preserved(self):
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        source_by_id = {
            "stroom.homework-tutor": "resources/HomeworkPrompt/v1.1.1",
            "stroom.shige-guide": "resources/ShiGePrompt/v1.1.1",
        }
        self.assertEqual({item["id"] for item in catalog["assistants"]}, set(source_by_id))
        for item in catalog["assistants"]:
            source = source_by_id[item["id"]]
            match = re.search(r"v(\d+\.\d+\.\d+)$", source)
            self.assertIsNotNone(match)
            self.assertEqual(item["version"], match.group(1))
            generated = (ROOT / "official_assistants" / item["file"]).read_bytes()
            _, body = generated.split(b"\n---\n", 1)
            self.assertEqual(body, (ROOT / source).read_bytes())

    def test_catalog_and_release_files_are_reproducible(self):
        subprocess.run([sys.executable, str(SCRIPT), "--check"], cwd=ROOT, check=True)


if __name__ == "__main__":
    unittest.main()
