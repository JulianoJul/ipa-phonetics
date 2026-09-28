from pathlib import Path

from tools.build import _html_diagnostics, build


def test_build_generates_one_self_contained_document() -> None:
    assert build(strict=True) == 0
    root = Path(__file__).resolve().parents[1]
    artifact = root / "dist" / "ipa.html"
    app = artifact.read_text(encoding="utf-8")
    assert artifact.stat().st_mode & 0o777 == 0o644
    assert "AUTO-GENERATED" in app
    assert "https://fonts.googleapis.com" not in app
    assert "window.PHONETIC_TEXTS" not in app
    assert "Daily Life" in app and "At the Coffee Shop" in app
    assert "Consonantes del Inglés Americano" in app
    assert app.count("<!doctype html>") == 1
    assert app.count("<html") == 1 and app.count("<head>") == 1 and app.count("<body>") == 1
    assert app.count("<style>") == 1 and app.count("<script>") == 1
    assert app.count("@font-face") == 4
    assert app.count("data-show-ipa checked") == 1 and app.count("data-show-stress checked") == 1
    practice_view = app.index('id="app-panel-practice"')
    assert app.index("data-show-ipa checked") > practice_view
    assert "data-show-ipa checked" not in app[:practice_view]
    assert all(f'data-tab-route="practice/{reading}"' in app for reading in ("daily-life", "science", "travel", "story", "dialogue"))
    assert 'data-tab-route="guide/phonics"' in app
    assert not (root / "dist" / "guia.html").exists()
    assert not (root / "dist" / "practica.html").exists()


def test_generated_html_validator_catches_inline_handlers() -> None:
    html = '<!doctype html><html lang="es"><meta charset="UTF-8"><button onclick="bad()"></button></html>'
    diagnostics = _html_diagnostics("bad.html", html)
    assert any(item.code == "B006" for item in diagnostics)
