# Stroom Prompts

This repository preserves source prompt collections and publishes a small, curated set of assistants for Stroom. Files under `resources/` are source material; their presence does not mean they are approved or published assistants. The current official catalog contains only the two entries listed in `official_assistants/catalog.json`.

## Repository layout

```text
resources/                   Preserved source collections and working material
  HomeworkPrompt/
  ShiGePrompt/
  YuYongPrompt/
  XianDaiWenPrompt/
official_assistants/         Stroom V1 release files and catalog
  catalog.json
  homework/<version>/assistant.md
  shige/<version>/assistant.md
tools/build_catalog.py       Deterministic release-file and catalog generator
tests/test_catalog.py        Catalog and release integrity tests
docs/prompt-format-spec.md   Source, versioning, and release conventions
```

The source collections retain their original languages, filenames, versions, drafts, references, and licenses. No source prompt is translated as part of migration or publication. `official_assistants/` is the Stroom-facing release layer; it is intentionally separate from source archives.

## Maintain and publish

1. Edit or add source material in the appropriate `resources/<collection>/` directory. Preserve its language and existing naming conventions. Use the format and promotion rules in [the prompt format specification](docs/prompt-format-spec.md) before treating a draft or unversioned file as a release candidate.
2. For an approved official assistant release, update its explicit source, stable ID, semantic version, and versioned output path in `tools/build_catalog.py`. Do not overwrite a previously published version; publish a new versioned path.
3. Generate and validate release artifacts, then run the focused test suite:

   ```sh
   python3 tools/build_catalog.py
   python3 tools/build_catalog.py --check
   python3 -m unittest discover -s tests -v
   ```

The generator prepends Stroom V1 YAML front matter to the source bytes without changing the prompt body. The catalog contains release metadata and paths; it does not contain prompt hashes. Keep `catalog.json` limited to assistants that have completed release review. The Stroom V1 format and field semantics are defined in [Stroom's remote assistant format](https://github.com/JohnXu22786/Stroom/blob/main/docs/remote-assistant-format.md).

Configure Stroom with the stable catalog URL `https://raw.githubusercontent.com/JohnXu22786/stroom-prompts/main/official_assistants/catalog.json`. Catalog file paths resolve relative to that catalog URL.
