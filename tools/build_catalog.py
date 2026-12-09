#!/usr/bin/env python3
"""Build and validate Stroom V1 official assistant Markdown and catalog."""

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSISTANTS = (
    {
        "id": "stroom.homework-tutor",
        "name": "作业辅导老师",
        "description": "引导学生识别并解答高中数理化题目",
        "emoji": "📚",
        "version": "1.1.1",
        "source": "resources/HomeworkPrompt/v1.1.1",
        "file": "homework/1.1.1/assistant.md",
    },
    {
        "id": "stroom.shige-guide",
        "name": "古代诗词阅读",
        "description": "用实战三步法引导中学生分析古代诗词",
        "emoji": "📜",
        "version": "1.1.1",
        "source": "resources/ShiGePrompt/v1.1.1",
        "file": "shige/1.1.1/assistant.md",
    },
)

ID_PATTERN = re.compile(r"^[a-z0-9]+(?:[.-][a-z0-9]+)*$")
VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+$")


def validate_mapping():
    """Reject ambiguous or inconsistent release mappings before generation."""
    ids = set()
    paths = set()
    for item in ASSISTANTS:
        required = {"id", "name", "description", "emoji", "version", "source", "file"}
        if set(item) != required:
            raise ValueError(f"Invalid mapping fields for {item.get('id', '<unknown>')}")
        if not ID_PATTERN.fullmatch(item["id"]):
            raise ValueError(f"Invalid assistant ID: {item['id']}")
        if item["id"] in ids:
            raise ValueError(f"Duplicate assistant ID: {item['id']}")
        ids.add(item["id"])
        if not VERSION_PATTERN.fullmatch(item["version"]):
            raise ValueError(f"Invalid semantic version: {item['version']}")
        source_version = re.search(r"(?:^|/)v?(\d+\.\d+\.\d+)$", item["source"])
        if not source_version or source_version.group(1) != item["version"]:
            raise ValueError(f"Source version does not match release version: {item['source']}")
        output_path = Path(item["file"])
        if output_path.is_absolute() or ".." in output_path.parts:
            raise ValueError(f"Release path must stay under official_assistants: {item['file']}")
        if output_path in paths:
            raise ValueError(f"Duplicate release path: {item['file']}")
        paths.add(output_path)
        source_path = ROOT / item["source"]
        if not source_path.is_file():
            raise ValueError(f"Missing source prompt: {item['source']}")


def markdown_bytes(item):
    body = (ROOT / item["source"]).read_bytes()
    metadata = (
        "---\n"
        "schemaVersion: 1\n"
        f"id: {item['id']}\n"
        f"name: {item['name']}\n"
        f"description: {item['description']}\n"
        f"emoji: {item['emoji']}\n"
        f"version: {item['version']}\n"
        "defaultToolNames: []\n"
        "extensions: {}\n"
        "---\n"
    ).encode("utf-8")
    return metadata + body


def outputs():
    validate_mapping()
    files = {}
    catalog_entries = []
    for item in ASSISTANTS:
        content = markdown_bytes(item)
        path = f"official_assistants/{item['file']}"
        files[path] = content
        catalog_entries.append(
            {
                "id": item["id"],
                "name": item["name"],
                "description": item["description"],
                "emoji": item["emoji"],
                "version": item["version"],
                "file": item["file"],
                "format": "stroom-markdown-yaml-v1",
                "requiresCapabilities": ["stroom.assistant.v1"],
            }
        )
    catalog = {
        "schemaVersion": 1,
        "catalogId": "johnxu22786.stroom-prompts",
        "assistants": catalog_entries,
    }
    files["official_assistants/catalog.json"] = (
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    ).encode("utf-8")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if generated files are stale")
    args = parser.parse_args()
    stale = []
    for relative, expected in outputs().items():
        path = ROOT / relative
        if args.check:
            if not path.exists() or path.read_bytes() != expected:
                stale.append(relative)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected)
    if stale:
        parser.exit(1, "Generated files are stale: " + ", ".join(stale) + "\n")
    if args.check:
        print("Stroom V1 catalog and prompt files are up to date.")
    else:
        print("Generated Stroom V1 catalog and prompt files.")


if __name__ == "__main__":
    main()
