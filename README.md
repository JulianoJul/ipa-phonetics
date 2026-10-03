# IPA Phonetics — American English Guide & Practice Toolkit

A Python static compiler, schema validator, and phonetic auditing toolkit for building a self-contained, 100% offline General American (GA) English pronunciation guide and reading-practice application.

Running the compiler produces a single standalone HTML file that opens directly via `file://` with zero external requests, zero local server requirements, and embedded typography:

- `dist/ipa.html` — unified Pronunciation Guide (in Spanish) and interactive Reading Practice app (five annotated English passages with connected-speech IPA)

## Features

- **Single-file offline build (`tools/build.py`)**: Compiles Markdown guide chapters, custom `.phon.md` annotated readings, Jinja2 templates, CSS/JS, and WOFF2 font subsets (`Source Serif 4` and `Source Code Pro`) into `dist/ipa.html`.
- **Custom `.phon.md` parser & schema validation (`tools/phon_parser.py`, `tools/validator.py`)**:
  - Parses `WORD{IPA}` tokens, inline/combined phonetic marks (`[mark:text]`, `+`), connected-speech boundary links (`~`, `~[combination]`, `~[assimilation]`, `~[intrusion]`, `~[gemination]`), and `@phrase` intonation/pause directives.
  - Validates YAML frontmatter against [`schema/reading.schema.json`](schema/reading.schema.json) and enforces phenomenon definitions and scopes from [`schema/phenomena.yml`](schema/phenomena.yml) with file, line, and column diagnostics.
- **Strict HTML & accessibility verification**: `--strict` and `--check` validate single-document integrity, ARIA tab/panel bindings, zero external assets, and zero inline event handlers. Atomic output guarantees `dist/ipa.html` stays intact if validation fails.
- **Phonetic audit pipeline (`tools/audit_phonetics.py`)**:
  - `make audit` reports phenomenon distribution across all five readings and verifies that every declared pedagogical focus has real examples.
  - `make audit-boundaries` inventories every contiguous word-to-word boundary across all passages into [`audit/boundaries.md`](audit/boundaries.md).
  - [`audit/approved_changes.yml`](audit/approved_changes.yml) maintains an auditable changelog of approved IPA realizations, cross-checked against historical baseline transcripts by `tests/test_legacy_parity.py`.
- **Accessible offline reading UX**:
  - Paired full-text/full-IPA layout (default) alongside interlinear word-by-word view.
  - Toggleable IPA visibility, stress highlighting, light/dark themes, and 100%–200% IPA font scaling with graceful degradation when browser storage is blocked.
  - Interactive word-detail popovers accessible via mouse hover, keyboard focus, and touch.

## Project Structure

```text
.
├── content/
│   ├── guide/                 # Five GA phonetics guide chapters (Markdown)
│   ├── readings/              # Five annotated reading passages (.phon.md)
│   └── legend_guide.md        # Canonical reference for phonetic legend marks
├── schema/
│   ├── phenomena.yml          # Registered phonetic marks, boundaries, tones, and scopes
│   └── reading.schema.json    # JSON Schema for reading YAML frontmatter
├── audit/
│   ├── approved_changes.yml   # Traceable manifest of approved IPA variants
│   ├── boundaries.md          # Generated word-boundary inventory across all readings
│   ├── current_coverage.yml   # Phenomenon coverage baseline
│   └── interface-review.md    # Offline UI & accessibility verification notes
├── src/
│   ├── templates/             # Jinja2 HTML templates (app, base, guide, practice)
│   ├── styles/                # Theme tokens, layout, typography, and phonetic styles
│   ├── scripts/               # Offline tab routing, reading settings, and word popovers
│   └── fonts/                 # Embedded WOFF2 subsets and SIL OFL licenses
├── tools/                     # Parser, validator, renderer, CLI builder, phonetic auditor
├── tests/                     # Pytest suite covering parser, validation, build, audit, parity
├── dist/
│   └── ipa.html               # Prebuilt standalone offline application (generated)
├── PRODUCT.md                 # Product scope, users, constraints, and principles
├── CHANGELOG.md               # Project history and migration provenance
├── Makefile                   # Audit and review-bundle helper targets
└── pyproject.toml             # Python 3.11+ package and test configuration
```

## Setup

Requires **Python 3.11+**.

Using [uv](https://docs.astral.sh/uv/) (recommended):

```bash
uv sync --extra dev
```

Or with standard `venv` and `pip`:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Build, Test & Audit

```bash
# Run the full test suite (parser, validator, renderer, build, audit, legacy parity)
uv run pytest

# Validate all sources and rebuild dist/ipa.html
uv run python -m tools.build --strict

# Verify dist/ipa.html is up to date without writing
uv run python -m tools.build --check

# Run strict phonetic coverage audit across all five readings
uv run python -m tools.audit_phonetics --strict
# or: make audit

# Regenerate the contiguous word-boundary inventory in audit/boundaries.md
make audit-boundaries
```

> **Note:** `dist/ipa.html` is a generated artifact. Edit content under `content/`, schemas under `schema/`, or UI templates/styles/scripts under `src/`, then rebuild with `python -m tools.build --strict`.

## Reading Format (`.phon.md`)

Each `.phon.md` file starts with YAML frontmatter validated by [`schema/reading.schema.json`](schema/reading.schema.json), followed by `::: block ... :::` sections (with optional `speaker="Name"` for dialogues) and `@phrase` directives:

```text
::: block
@phrase tone=fall pauseBefore=short
walked{wɔːkt}~[combination]down{daʊn}.
:::
```

- **Tokens**: Written `ORTHOGRAPHY{IPA}` with trailing punctuation placed after `}`. Each token stores its connected-speech IPA fragment rather than an isolated dictionary citation.
- **Inline marks**: Written `[mark:text]` and combinable with `+` (e.g., `[elision:h]er{[weak-form:ər]}`).
- **Boundaries**: `~` connects adjacent words for linking and accepts boundary marks without `:text`, such as `~[combination]`, `~[assimilation]`, `~[intrusion]` (requiring final `[j]`/`[w]` before a vowel), or `~[gemination]` (requiring shared `[Cː]` without duplicating the consonant on the right token).
- **Phrases**: `@phrase` supports `tone` (`none`, `fall`, `rise`, `fall-rise`, `level`, `high-rise`), `pauseBefore` (`none`, `short`, `medium`), and `toneTarget` (`last` or a 1-based word index).
- **Registry**: Allowed mark keys, scopes, and canonical labels are defined in [`schema/phenomena.yml`](schema/phenomena.yml) and documented in [`content/legend_guide.md`](content/legend_guide.md).

## Documentation & Licenses

- **Product specification & principles**: [`PRODUCT.md`](PRODUCT.md)
- **Release history & migration hashes**: [`CHANGELOG.md`](CHANGELOG.md)
- **Embedded font licenses**: SIL Open Font License files under `src/fonts/` (`SourceSerif4-OFL.txt`, `SourceCodePro-OFL.txt`)
