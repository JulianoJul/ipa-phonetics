from pathlib import Path

from tools.build import _html_diagnostics, build


def test_build_generates_both_self_contained_documents() -> None:
    assert build(strict=True) == 0
    root = Path(__file__).resolve().parents[1]
    guide = (root / "dist" / "guia.html").read_text(encoding="utf-8")
    practice = (root / "dist" / "practica.html").read_text(encoding="utf-8")
    assert "AUTO-GENERATED" in guide and "AUTO-GENERATED" in practice
    assert "https://fonts.googleapis.com" not in guide + practice
    assert "window.PHONETIC_TEXTS" not in guide + practice
    assert "Daily Life" in practice and "At the Coffee Shop" in practice
    assert "Consonantes del Inglés Americano" in guide


def test_generated_html_validator_catches_inline_handlers() -> None:
    html = '<!doctype html><html lang="es"><meta charset="UTF-8"><button onclick="bad()"></button></html>'
    diagnostics = _html_diagnostics("bad.html", html)
    assert any(item.code == "B006" for item in diagnostics)
