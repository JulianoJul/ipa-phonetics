"""Checks migration parity while allowing only manifest-approved changes."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
import yaml

from tools.migrate_legacy import CLASS_TO_TONE, TreeParser, _marked_leaves, _strip_trailing_punctuation
from tools.phon_parser import parse_reading
from tools.validator import load_phenomena


ROOT = Path(__file__).resolve().parents[1]
LEGACY_RELATIVE = "legacy/practica_lectura_fonetica_v4_auditada.html"


def _legacy_html() -> str | None:
    working_copy = ROOT / LEGACY_RELATIVE
    if working_copy.exists():
        return working_copy.read_text(encoding="utf-8")
    commits = subprocess.run(
        ["git", "log", "--all", "--format=%H", "--", LEGACY_RELATIVE],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    for revision in commits.stdout.splitlines():
        result = subprocess.run(
            ["git", "show", f"{revision}:{LEGACY_RELATIVE}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if result.returncode == 0:
            return result.stdout
    return None


def _plain(value: str) -> str:
    return value.strip("/")


def _approved_change(changes: list[dict], reading: str, block: int, mark: str | None = None) -> list[dict]:
    return [
        item
        for item in changes
        if item.get("reading") == reading
        and item.get("block") == block
        and item.get("status") == "approved"
        and (mark is None or mark in item.get("marks", []))
    ]


def _latest_after(change: dict, changes: list[dict]) -> str:
    """Follow explicit approved history rather than rewriting its original IPA."""
    seen = set()
    while "supersededBy" in change:
        ident = change["supersededBy"]
        assert ident not in seen, "Ciclo en el historial de variantes"
        seen.add(ident)
        replacement = next(item for item in changes if item.get("id") == ident)
        assert replacement["status"] == "approved"
        assert (replacement["reading"], replacement["block"]) == (change["reading"], change["block"])
        assert replacement["before"] == change["after"]
        change = replacement
    return change["after"]


def test_migrated_readings_match_legacy_except_manifest_approved_changes() -> None:
    html = _legacy_html()
    if html is None:
        pytest.skip("No está disponible el HTML de referencia en el árbol ni en el historial Git.")

    parser = TreeParser()
    parser.feed(html)
    sections = {item.attrs.get("id", "").removeprefix("tab-"): item for item in parser.root.find_all("section", "tab-panel")}
    mapping = {
        "daily": "daily-life",
        "science": "science",
        "travel": "travel",
        "story": "story",
        "dialogue": "dialogue",
    }
    phenomena = load_phenomena(ROOT / "schema" / "phenomena.yml")
    changes = yaml.safe_load((ROOT / "audit" / "approved_changes.yml").read_text(encoding="utf-8"))["changes"]
    assert all(change["status"] in {"proposed", "approved", "rejected"} for change in changes)
    compared = 0

    for old_id, new_id in mapping.items():
        old_blocks = sections[old_id].find_all("div", "rp")
        reading, diagnostics = parse_reading(ROOT / "content" / "readings" / f"{new_id}.phon.md", phenomena["marks"])
        assert diagnostics == []
        assert len(old_blocks) == len(reading.blocks)
        for block_index, (old_block, new_block) in enumerate(zip(old_blocks, reading.blocks, strict=True), start=1):
            old_words = []
            for child in old_block.children:
                if getattr(child, "tag", None) != "span" or "wt" not in child.classes():
                    continue
                orth = next(item for item in child.find_all("span") if "el" in item.classes())
                ipa = next(item for item in child.find_all("span") if "fl" in item.classes())
                orth_text = orth.text()
                orth_leaves, _ = _strip_trailing_punctuation(_marked_leaves(orth)[0])
                ipa_leaves, tone_classes, link = _marked_leaves(ipa)
                ipa_leaves, punctuation = _strip_trailing_punctuation(ipa_leaves)
                old_words.append((
                    orth_text,
                    "".join(value for value, _ in ipa_leaves),
                    {mark for _, marks in orth_leaves + ipa_leaves for mark in marks},
                    punctuation,
                    tone_classes,
                    link,
                ))

            new_words = [(phrase, token) for phrase in new_block.phrases for token in phrase.tokens]
            assert len(old_words) == len(new_words), f"cantidad de palabras: {new_id}"
            for word_index, (old, (phrase, token)) in enumerate(zip(old_words, new_words, strict=True)):
                old_orth, old_ipa, old_marks, punctuation, tone_classes, old_link = old
                new_orth = token.punctuation_before + "".join(item.value for item in token.orthography) + token.punctuation_after
                new_ipa = "".join(item.value for item in token.ipa)
                assert old_orth == new_orth
                assert punctuation == token.punctuation_after

                new_marks = {mark for segment in (*token.orthography, *token.ipa) for mark in segment.marks}
                new_marks.update(token.boundary_after.phenomena)
                added_marks = new_marks - old_marks
                approved_marks = {
                    mark
                    for item in _approved_change(changes, new_id, block_index)
                    for mark in item.get("marks", [])
                }
                assert added_marks <= approved_marks, f"marcas no aprobadas en {new_id}, bloque {block_index}: {added_marks - approved_marks}"
                removed_marks = old_marks - new_marks
                if removed_marks:
                    allowed_legacy_alias = removed_marks == {"glottal"} and bool(
                        approved_marks & {"glottal-replacement", "glottal-reinforcement"}
                    )
                    assert allowed_legacy_alias, f"marcas eliminadas sin trazabilidad en {new_id}, bloque {block_index}: {removed_marks}"

                if old_ipa != new_ipa:
                    matches = [
                        item
                        for item in _approved_change(changes, new_id, block_index)
                        if _plain(old_ipa) in _plain(item["before"])
                        and _plain(new_ipa) in _plain(_latest_after(item, changes))
                    ]
                    assert matches, f"IPA cambió sin aprobación en {new_id}, bloque {block_index}: {old_ipa} → {new_ipa}"

                new_link = token.boundary_after.connected
                if old_link != new_link:
                    following_old = old_words[word_index + 1][0] if word_index + 1 < len(old_words) else ""
                    context_words = {old_orth.strip(".,?!…—").lower(), following_old.strip(".,?!…—").lower()}
                    allowed_link = any(
                        context_words.issubset(set(item["text"].lower().replace(";", " ").split()))
                        for item in _approved_change(changes, new_id, block_index)
                    )
                    assert allowed_link, f"límite linking cambió sin aprobación en {new_id}, bloque {block_index}: {old_orth} {following_old}"

                expected_tones = {CLASS_TO_TONE[name] for name in tone_classes if name in CLASS_TO_TONE}
                if expected_tones:
                    assert phrase.tone in expected_tones
                compared += 1

    assert compared == 331
