from __future__ import annotations

from pathlib import Path

import pytest

from tools.phon_parser import _parse_tokens, parse_reading
from tools.validator import load_phenomena


ROOT = Path(__file__).resolve().parents[1]
PHENOMENA = load_phenomena(ROOT / "schema" / "phenomena.yml")


def write_reading(path: Path, body: str, *, ident: str = "sample", kind: str = "reading") -> Path:
    metadata = [
        "schemaVersion: 1", f"id: {ident}", "order: 1", f"kind: {kind}",
        "navTitle: Sample", "title: Sample Reading", "subtitle: Lectura de prueba",
        "level:", "  min: A2", "  max: B1", "topic:", "  id: test-topic",
        "  label: Prueba", "focus: [schwa]", "instructions: Practica esta lectura.",
    ]
    path.write_text("---\n" + "\n".join(metadata) + "\n---\n" + body, encoding="utf-8")
    return path


def test_parse_segments_punctuation_and_linking(tmp_path: Path) -> None:
    source = write_reading(
        tmp_path / "sample.phon.md",
        "::: block\n@phrase tone=rise\n[stress:Ev]ery{[stress:ˈɛv][weak-form:ri]}~morning{ˈmɔːrnɪŋ}?\n:::\n",
    )
    reading, diagnostics = parse_reading(source, PHENOMENA["marks"])
    assert diagnostics == []
    phrase = reading.blocks[0].phrases[0]
    assert phrase.tone == "rise"
    assert phrase.tokens[0].orthography[0].marks == ["stress"]
    assert phrase.tokens[0].ipa[1].marks == ["weak-form"]
    assert phrase.tokens[0].boundary_after.connected is True
    assert phrase.tokens[0].boundary_after.phenomena == []
    assert phrase.tokens[1].punctuation_after == "?"


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("word{ipa", "P032"),
        ("word{[unknown:x]}", "P025"),
        ("word{[stress:]}", "P024"),
        ("word{[stress:x}", "P021"),
        ("word{ipa}}", "P030"),
        ("word{ipa]}", "P027"),
        ("word{[ph-short:ɪ]}", "P026"),
    ],
)
def test_invalid_token_reports_code_and_location(source: str, expected: str, tmp_path: Path) -> None:
    parsed, diagnostics = _parse_tokens(source, path=tmp_path / "bad.phon.md", line=12, mark_definitions=PHENOMENA["marks"])
    assert parsed or diagnostics
    assert any(item.code == expected and item.location.line == 12 for item in diagnostics)


def test_each_word_requires_ipa(tmp_path: Path) -> None:
    source = write_reading(tmp_path / "missing-ipa.phon.md", "::: block\n@phrase\nword\n:::\n")
    _, diagnostics = parse_reading(source, PHENOMENA["marks"])
    assert any(item.code == "P030" for item in diagnostics)


def test_directives_validate_tone_and_link_edges(tmp_path: Path) -> None:
    source = write_reading(
        tmp_path / "bad-directive.phon.md",
        "::: block\n@phrase tone=banana\nword{wɜːd}~\n:::\n",
    )
    _, diagnostics = parse_reading(source, PHENOMENA["marks"])
    codes = {item.code for item in diagnostics}
    assert "P056" in codes
    assert "P035" in codes


def test_boundary_annotations_are_attached_to_the_left_token(tmp_path: Path) -> None:
    parsed, diagnostics = _parse_tokens(
        "walked{wɔːkt}~[combination]down{daʊn}",
        path=tmp_path / "boundary.phon.md",
        line=4,
        mark_definitions=PHENOMENA["marks"],
    )
    assert diagnostics == []
    assert len(parsed) == 2
    assert parsed[0].boundary_after.connected is True
    assert parsed[0].boundary_after.phenomena == ["combination"]
    assert parsed[1].boundary_after.connected is False


def test_boundary_annotation_rejects_unknown_scope_and_spaces(tmp_path: Path) -> None:
    parsed, diagnostics = _parse_tokens(
        "ten{tɛm}~[stress] minutes{mɪnɪts}",
        path=tmp_path / "bad-boundary.phon.md",
        line=8,
        mark_definitions=PHENOMENA["marks"],
    )
    assert parsed
    assert {item.code for item in diagnostics} >= {"P026", "P035"}


def test_boundary_at_phrase_start_reports_missing_left_token(tmp_path: Path) -> None:
    parsed, diagnostics = _parse_tokens(
        "~[combination]word{wɜːd}",
        path=tmp_path / "missing-left.phon.md",
        line=10,
        mark_definitions=PHENOMENA["marks"],
    )
    assert len(parsed) == 1
    assert any(item.code == "P035" and item.location.column == 1 for item in diagnostics)
