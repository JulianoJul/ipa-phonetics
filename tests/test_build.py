from pathlib import Path
import re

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
    assert 'min="100" max="200" step="10" value="100" data-ipa-font-scale' in app
    assert "phonetics.ipaScale" in app
    assert "--ipa-font-scale" in app
    assert 'name="ipa-layout" value="paired" data-ipa-layout checked> Lectura completa arriba, IPA completo debajo' in app
    assert 'name="ipa-layout" value="interlinear" data-ipa-layout> Palabra e IPA juntos</label>' in app
    assert "Palabra e IPA juntos (actual)" not in app
    assert "phonetics.ipaLayout" in app
    assert 'class="read-block reading-full"' in app
    assert 'class="reading-full-text"' in app and 'class="reading-full-ipa"' in app
    first_reading = app[app.index('id="practice-panel-daily-life"'):app.index('id="practice-panel-science"')]
    full = first_reading[first_reading.index('class="reading-full-text"'):]
    assert full.index('data-preview-word="Every"') < full.index('data-preview-word="First"') < full.index('class="reading-full-ipa"')
    assert full.index('data-preview-word="minutes"') < full.index('class="reading-full-ipa"')
    assert full.index('class="reading-full-ipa"') < full.index('class="ipa-line-word fl"')
    assert 'data-preview-definitions=' in app and 'id="ipa-word-preview"' in app
    assert 'body:has([data-ipa-layout="paired"]:checked)' in app
    practice_view = app.index('id="app-panel-practice"')
    settings = app[app.index('class="ipa-settings-panel"'):app.index('</details>', app.index('class="ipa-settings-panel"'))]
    assert 'data-show-ipa checked' in settings and 'data-show-stress checked' in settings
    assert 'data-ipa-font-scale' in settings and 'data-ipa-layout' in settings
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


def test_guide_table_header_ink_follows_the_theme() -> None:
    css = (Path(__file__).resolve().parents[1] / "src" / "styles" / "guide.css").read_text(encoding="utf-8")
    header = re.search(r"\.guide-content th\s*\{([^}]*)\}", css)
    assert header is not None
    assert re.search(r"\bbackground:\s*var\(--accent\)", header[1])
    assert re.search(r"\bcolor:\s*var\(--bg\)", header[1])
