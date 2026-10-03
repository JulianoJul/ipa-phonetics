from __future__ import annotations

from pathlib import Path

import pytest

from tools.phon_parser import parse_reading
from tools.validator import load_phenomena, validate_readings


ROOT = Path(__file__).resolve().parents[1]
PHENOMENA = load_phenomena(ROOT / "schema" / "phenomena.yml")
SCHEMA = ROOT / "schema" / "reading.schema.json"


def source(path: Path, *, ident: str, order: int, body: str, kind: str = "reading", focus: str = "schwa") -> Path:
    metadata = [
        "schemaVersion: 1", f"id: {ident}", f"order: {order}", f"kind: {kind}",
        "navTitle: Test", "title: Test", "subtitle: Test", "level: {min: A2, max: B1}",
        "topic: {id: test, label: Test}", f"focus: [{focus}]", "instructions: Test.",
    ]
    path.write_text("---\n" + "\n".join(metadata) + "\n---\n" + body, encoding="utf-8")
    return path


def test_duplicate_id_order_focus_and_speaker_are_reported(tmp_path: Path) -> None:
    body = "::: block\n@phrase tone=fall\nword{wɜːd}\n:::\n"
    first_path = source(tmp_path / "one.phon.md", ident="same", order=1, body=body)
    second_path = source(tmp_path / "two.phon.md", ident="same", order=1, body=body, kind="dialogue", focus="unknown")
    first, first_diags = parse_reading(first_path, PHENOMENA["marks"])
    second, second_diags = parse_reading(second_path, PHENOMENA["marks"])
    assert first_diags == second_diags == []
    diagnostics = validate_readings([first, second], PHENOMENA, SCHEMA)
    codes = {item.code for item in diagnostics}
    assert {"V002", "V003", "V005", "V006"}.issubset(codes)


def test_ipa_punctuation_must_be_declared_once(tmp_path: Path) -> None:
    path = source(tmp_path / "punct.phon.md", ident="punct", order=1, body="::: block\n@phrase\nhello{həˈloʊ.}\n:::\n")
    reading, parse_diagnostics = parse_reading(path, PHENOMENA["marks"])
    assert parse_diagnostics == []
    diagnostics = validate_readings([reading], PHENOMENA, SCHEMA)
    assert any(item.code == "V016" for item in diagnostics)


def test_bad_tone_target_is_rejected(tmp_path: Path) -> None:
    path = source(tmp_path / "tone.phon.md", ident="tone", order=1, body="::: block\n@phrase tone=rise toneTarget=2\nhello{həˈloʊ}\n:::\n")
    reading, _ = parse_reading(path, PHENOMENA["marks"])
    diagnostics = validate_readings([reading], PHENOMENA, SCHEMA)
    assert any(item.code == "V012" for item in diagnostics)


def test_new_boundary_marks_require_realizations_in_ipa(tmp_path: Path) -> None:
    cases = (
        ("she{ʃi}~[intrusion]always{ˈɔːlweɪz}", "V026"),
        ("sleep{sliːp}~[gemination]plays{pleɪz}", "V027"),
        ("sleep{sliːpː}~[gemination]plays{pleɪz}", "V027"),
    )
    for index, (body, expected) in enumerate(cases):
        path = source(tmp_path / f"invalid-{index}.phon.md", ident=f"invalid-{index}", order=index + 1, body=f"::: block\n@phrase\n{body}\n:::\n")
        reading, parse_diagnostics = parse_reading(path, PHENOMENA["marks"])
        assert parse_diagnostics == []
        assert expected in {item.code for item in validate_readings([reading], PHENOMENA, SCHEMA)}


def test_unreleased_stop_must_contain_the_no_release_diacritic(tmp_path: Path) -> None:
    path = source(tmp_path / "stop.phon.md", ident="stop", order=1, body="::: block\n@phrase\nwalked{wɔːk[unreleased-stop:t]}~down{daʊn}\n:::\n")
    reading, parse_diagnostics = parse_reading(path, PHENOMENA["marks"])
    assert parse_diagnostics == []
    assert "V028" in {item.code for item in validate_readings([reading], PHENOMENA, SCHEMA)}


@pytest.mark.parametrize("body", [
    "lighthouse{ˈlaɪthaʊsː}~[gemination]stood{tʊd}",
    "las[elision:t]{læsː}~[gemination]summer{ˈʌmər}",
    "makes{meɪksː}~[gemination]scrambled{ˈkræmbəld}",
    "about{əˈbaʊtː}~[gemination]ten{ɛmː}~[assimilation+gemination]minutes{ˈɪnɪts}",
])
def test_gemination_uses_surface_ipa_not_spelling(tmp_path: Path, body: str) -> None:
    path = source(tmp_path / "gemination.phon.md", ident="gemination", order=1,
                  focus="gemination", body=f"::: block\n@phrase\n{body}\n:::\n")
    reading, diagnostics = parse_reading(path, PHENOMENA["marks"])
    assert diagnostics == []
    assert validate_readings([reading], PHENOMENA, SCHEMA) == []


def test_marks_need_not_all_be_pedagogical_focus(tmp_path: Path) -> None:
    path = source(tmp_path / "focus.phon.md", ident="focus", order=1,
                  body="::: block\n@phrase\nabout{əˈbaʊtː}~[gemination]ten{ɛn}\n:::\n")
    reading, diagnostics = parse_reading(path, PHENOMENA["marks"])
    assert diagnostics == []
    assert validate_readings([reading], PHENOMENA, SCHEMA) == []
