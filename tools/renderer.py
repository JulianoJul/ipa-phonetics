"""HTML renderer for typed readings and self-contained output documents."""

from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

from tools.guide_parser import render_guide_markdown
from tools.models import Block, Phrase, Reading, Segment, Token


def _segment_html(segment: Segment, target: str, phenomena: dict[str, Any]) -> str:
    value = escape(segment.value, quote=False)
    names = list(segment.marks)
    indicators = ""
    if "glottal" in names and "ʔ" not in segment.value:
        indicators += '<span class="mark-indicator" aria-hidden="true">ʔ</span>'
    if target == "ipa" and "yod-drop" in names:
        indicators += '<span class="mark-indicator yod-indicator" aria-hidden="true">ʲ</span>'
    value += indicators
    for name in reversed(names):
        definition = phenomena["marks"].get(name)
        if definition:
            css_class = escape(definition["cssClass"], quote=True)
            value = f'<span class="{css_class}" data-mark="{escape(name, quote=True)}">{value}</span>'
    return value


def _render_segments(segments: list[Segment], target: str, phenomena: dict[str, Any]) -> str:
    return "".join(_segment_html(segment, target, phenomena) for segment in segments)


def _token_html(token: Token, tone: str, phenomena: dict[str, Any]) -> str:
    orth = _render_segments(token.orthography, "orthography", phenomena)
    ipa = _render_segments(token.ipa, "ipa", phenomena)
    before = escape(token.punctuation_before, quote=False)
    after = escape(token.punctuation_after, quote=False)
    tone_class = phenomena["tones"].get(tone, {}).get("cssClass")
    if tone_class:
        ipa = f'<span class="{escape(tone_class, quote=True)}">{ipa}</span>'
    if token.boundary_after == "link":
        ipa += '<span class="sp-link" aria-label="linking">⌣</span>'
    return (
        f'<span class="wt"><span class="el">{before}{orth}{after}</span>'
        f'<span class="fl">{before}{ipa}{after}</span></span>'
    )


def _tone_index(phrase: Phrase) -> int | None:
    if phrase.tone == "none" or not phrase.tokens:
        return None
    if phrase.tone_target == "last":
        return len(phrase.tokens) - 1
    if isinstance(phrase.tone_target, int) and 1 <= phrase.tone_target <= len(phrase.tokens):
        return phrase.tone_target - 1
    return None


def render_block(block: Block, phenomena: dict[str, Any]) -> Markup:
    pieces = ['<div class="rp">']
    if block.speaker:
        pieces.append(f'<span class="speaker">{escape(block.speaker, quote=False)}:</span>')
    for phrase in block.phrases:
        if phrase.pause_before != "none":
            pieces.append(f'<span class="pause pause-{escape(phrase.pause_before, quote=True)}" aria-label="pausa breve"> </span>')
        tone_index = _tone_index(phrase)
        for index, token in enumerate(phrase.tokens):
            tone = phrase.tone if index == tone_index else "none"
            pieces.append(_token_html(token, tone, phenomena))
    for note in block.notes:
        pieces.append(f'<span class="fnote">{escape(note, quote=False)}</span>')
    pieces.append("</div>")
    return Markup("\n".join(pieces))


def render_reading(reading: Reading, phenomena: dict[str, Any]) -> dict[str, Any]:
    meta = reading.metadata
    focus_labels = phenomena.get("focus", {})
    return {
        "id": meta.id,
        "order": meta.order,
        "kind": meta.kind,
        "nav_title": meta.nav_title,
        "title": meta.title,
        "subtitle": meta.subtitle,
        "level": f"{meta.level_min}–{meta.level_max}",
        "topic": meta.topic["label"],
        "focus": [focus_labels.get(item, item) for item in meta.focus],
        "instructions": meta.instructions,
        "blocks": [render_block(block, phenomena) for block in reading.blocks],
    }


def build_environment(root: Path) -> Environment:
    return Environment(
        loader=FileSystemLoader(root / "src" / "templates"),
        autoescape=select_autoescape(["html", "j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def _read_css(root: Path, names: list[str]) -> str:
    return "\n".join((root / "src" / "styles" / name).read_text(encoding="utf-8") for name in names)


def _read_js(root: Path, names: list[str]) -> str:
    return "\n".join((root / "src" / "scripts" / name).read_text(encoding="utf-8") for name in names)


def _font_css(root: Path) -> str:
    import base64

    latin_range = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
    extended_range = "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF"
    fonts = [
        ("Source Serif 4", "SourceSerif4-Latin.woff2", "400 700", latin_range),
        ("Source Serif 4", "SourceSerif4-LatinExt.woff2", "400 700", extended_range),
        ("Source Code Pro", "SourceCodePro-Latin.woff2", "400", latin_range),
        ("Source Code Pro", "SourceCodePro-LatinExt.woff2", "400", extended_range),
    ]
    rules: list[str] = []
    for family, filename, weight, unicode_range in fonts:
        path = root / "src" / "fonts" / filename
        if path.exists():
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            rules.append(
                f'@font-face{{font-family:"{family}";font-style:normal;font-weight:{weight};font-display:swap;'
                f'src:url(data:font/woff2;base64,{encoded}) format("woff2");unicode-range:{unicode_range};}}'
            )
    return "\n".join(rules)


def render_guide(root: Path, phenomena: dict[str, Any]) -> str:
    classes = {definition["cssClass"] for definition in phenomena["marks"].values()}
    guide_files = sorted((root / "content" / "guide").glob("*.md"))
    content = []
    for path in guide_files:
        slug = path.stem.split("-", 1)[-1]
        label = {
            "phonics": "Phonics",
            "habla-americana": "Habla Americana",
            "entonacion": "Entonación",
            "ejemplos": "Ejemplos",
            "referencia-ipa": "Referencia IPA",
        }.get(slug, slug.replace("-", " ").title())
        sanitized = render_guide_markdown(path, path.read_text(encoding="utf-8"), classes)
        content.append({"id": slug, "label": label, "html": sanitized})
    context = {
        "title": "Guía Maestra de Fonética Inglesa",
        "subtitle": "Ortografía · IPA · Habla Americana · Entonación — General American (GA)",
        "css": _font_css(root) + _read_css(root, ["tokens.css", "phonetics.css", "common.css", "guide.css"]),
        "js": _read_js(root, ["common.js"]),
        "guide_sections": content,
        "marks": phenomena["marks"],
        "tones": {key: value for key, value in phenomena["tones"].items() if key != "none"},
    }
    return build_environment(root).get_template("guia.html.j2").render(**context)


def render_practice(root: Path, readings: list[Reading], phenomena: dict[str, Any]) -> str:
    rendered_readings = [render_reading(item, phenomena) for item in sorted(readings, key=lambda r: r.metadata.order)]
    context = {
        "title": "Práctica de Lectura Fonética",
        "subtitle": "Inglés Americano (GA) · texto + fonética coloreada · palabra a palabra",
        "css": _font_css(root) + _read_css(root, ["tokens.css", "phonetics.css", "common.css", "practice.css"]),
        "js": _read_js(root, ["common.js", "practice.js"]),
        "readings": rendered_readings,
        "marks": phenomena["marks"],
        "tones": {key: value for key, value in phenomena["tones"].items() if key != "none"},
    }
    return build_environment(root).get_template("practica.html.j2").render(**context)
