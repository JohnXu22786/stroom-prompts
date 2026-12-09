# Prompt Source and Release Format Specification

This document defines how source prompt collections in this repository relate to assistants published for Stroom. It does not rewrite or translate prompt content. Source files keep their authored language and wording; release generation adds only the metadata required by Stroom V1.

## Directory responsibilities

- `resources/` holds preserved source collections, including published source versions, previews, drafts, research material, documentation, and licenses. A file's presence here does not imply that it is publishable or officially released.
- `official_assistants/` holds only reviewed Stroom release files and `catalog.json`. Each catalog entry must point to one versioned Markdown release file.
- `tools/build_catalog.py` is the source of truth for the explicit mapping from an approved source file to its Stroom ID, metadata, semantic version, and output path. Running it writes release files and the catalog deterministically.
- `tests/` verifies the generated catalog schema, release metadata, version identities, and preservation of source prompt bytes in generated bodies.

The preserved collections currently live at `resources/HomeworkPrompt/`, `resources/ShiGePrompt/`, `resources/YuYongPrompt/`, and `resources/XianDaiWenPrompt/`. Keep their internal layout and content intact unless a separately approved source-content change requires otherwise.

## Source version names and release eligibility

The source collections use several historical filename styles. Interpret a name only as far as its explicit text allows:

| Existing source marker | Interpretation for source maintenance | Release version treatment |
| --- | --- | --- |
| `vMAJOR.MINOR.PATCH` (for example `v1.1.1`) | Explicit semantic version label | The numeric triplet may be used as the Stroom semantic version after release review. |
| `core-vMAJOR.MINOR.PATCH` (for example `core-v1.1.2`) | A versioned core prompt variant; `core-` is part of the source naming convention | The numeric triplet is a candidate version only. The variant must be deliberately selected and reviewed before publication. |
| `*-preview` (for example `core-v0.1.0-preview`) | Preview or pre-release material | Not an official release by itself. Do not silently remove the preview status or publish it as the corresponding stable version. |
| `source-*`, `source-<description>`, `其他课程顺带讲到的`, or other descriptive labels | Reference material, extracts, experiments, or working notes | No semantic release version is implied; not eligible until an owner selects and reviews it as a complete prompt. |
| Unversioned or ambiguously named files | Historical source material with no reliable release version encoded in its name | Do not infer a version from directory order or content. Assign a version explicitly in the release mapping only after review. |

These rules describe current names; they do not rename archived files or decide that any particular preview or draft is ready. A source is eligible only when a maintainer has selected a specific complete file, confirmed its intended audience and language, reviewed its content, and explicitly mapped it in `tools/build_catalog.py`. Material not selected in that mapping stays out of the official catalog. The initial release inventory selects only the clearly finalized `resources/HomeworkPrompt/v1.1.1` and `resources/ShiGePrompt/v1.1.1` prompts. Alpha/beta variants, previews, raw reference material, working notes, and unversioned files remain archived and unpublished.

Use standard `MAJOR.MINOR.PATCH` semantic versions for Stroom releases. Keep the source label unchanged. For a selected `v1.1.1` source, for example, the release version can be `1.1.1`; a `core-v1.1.2` source may be released as `1.1.2` only if that exact variant is intentionally approved. Preview names are not stable versions: review and approve the content first, then choose the next appropriate release version rather than mechanically stripping a suffix.

## Stable IDs and versioned release paths

An assistant ID identifies the assistant across its releases and must remain stable when the assistant's name, description, or version changes. Current IDs are `stroom.homework-tutor` and `stroom.shige-guide`. Add a new ID only for a distinct assistant; do not reuse an existing ID for unrelated prompt material.

Each release uses a path containing the assistant family and exact semantic version, such as `homework/1.1.1/assistant.md` or `shige/1.1.1/assistant.md`. Treat a published versioned path as immutable. A prompt change after publication requires a new semantic version and a new output path. Update the explicit mapping in `tools/build_catalog.py`; the catalog is generated from that mapping and must not include unapproved source material.

## Stroom V1 Markdown format

The Stroom-facing file is UTF-8 Markdown with a YAML front matter block followed by the prompt body. The block starts with `---`, contains `schemaVersion: 1` and the fields required by Stroom V1, and ends with its own `---` line. The current generator emits these fields:

```yaml
schemaVersion: 1
id: stroom.example-assistant
name: Assistant display name
description: Short description
emoji: "📚"
version: 1.0.0
defaultToolNames: []
extensions: {}
```

The complete field requirements, parsing rules, and compatibility semantics are governed by [Stroom's remote assistant format specification](https://github.com/JohnXu22786/Stroom/blob/main/docs/remote-assistant-format.md). This repository must not invent additional Stroom schema fields. Metadata must agree with the corresponding catalog entry.

The prompt body begins immediately after the closing front matter delimiter and newline. The generator appends the selected source file's bytes verbatim: it must not translate, normalize line endings, trim whitespace, add a final newline, or otherwise edit the body. The generated file's total bytes therefore consist of the UTF-8 front matter followed by the exact source bytes.

## Catalog and integrity rules

`official_assistants/catalog.json` is UTF-8 JSON with a final newline and `schemaVersion: 1`. Each entry records the stable `id`, display `name`, `description`, `emoji`, semantic `version`, path relative to `official_assistants/`, `format: stroom-markdown-yaml-v1`, and required capability `stroom.assistant.v1`. Prompt-download integrity hashes are intentionally not part of this catalog or release format.

Generate all versioned release files and the catalog together with:

```sh
python3 tools/build_catalog.py
```

Check that committed artifacts match the current explicit source mapping with:

```sh
python3 tools/build_catalog.py --check
python3 -m unittest discover -s tests -v
```

Every catalog path must exist, each entry's metadata must match its file, each source version must match its release version, and each generated body must match the selected source bytes exactly. Keep only actively approved Stroom releases in the catalog; source archives, drafts, previews, and unselected materials are not catalog entries. The GitHub Actions workflow checks generator freshness and runs the focused catalog tests on changes to release inputs.
