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
    for name in reversed(names):
        definition = phenomena["marks"].get(name)
        if definition:
            css_class = escape(definition["cssClass"], quote=True)
            value = f'<span class="{css_class}" data-mark="{escape(name, quote=True)}">{value}</span>'
    return value


def _render_segments(segments: list[Segment], target: str, phenomena: dict[str, Any]) -> str:
    return "".join(_segment_html(segment, target, phenomena) for segment in segments)


def _preview_attributes(token: Token, tone: str) -> str:
    effects = [mark for segment in token.orthography + token.ipa for mark in segment.marks]
    if token.boundary_after.connected:
        effects.append("linking")
    effects.extend(token.boundary_after.phenomena)
    if tone != "none":
        effects.append(f"tone-{tone}")
    orth = "".join(segment.value for segment in token.orthography)
    ipa = "".join(segment.value for segment in token.ipa)
    return (
        f' data-preview-word="{escape(orth, quote=True)}"'
        f' data-preview-ipa="{escape(ipa, quote=True)}"'
        f' data-preview-effects="{escape(" ".join(dict.fromkeys(effects)), quote=True)}"'
        ' tabindex="0" role="button"'
    )


def _token_html(token: Token, tone: str, phenomena: dict[str, Any]) -> str:
    orth = _render_segments(token.orthography, "orthography", phenomena)
    ipa = _render_segments(token.ipa, "ipa", phenomena)
    before = escape(token.punctuation_before, quote=False)
    after = escape(token.punctuation_after, quote=False)
    tone_class = phenomena["tones"].get(tone, {}).get("cssClass")
    if tone_class:
        ipa = f'<span class="{escape(tone_class, quote=True)}">{ipa}</span>'
    return (
        f'<span class="wt"{_preview_attributes(token, tone)}><span class="el">{before}{orth}{after}</span>'
        f'<span class="fl">{before}{ipa}{after}</span></span>'
    )


def _token_orthography_line_html(token: Token, tone: str, phenomena: dict[str, Any]) -> str:
    orth = _render_segments(token.orthography, "orthography", phenomena)
    before = escape(token.punctuation_before, quote=False)
    after = escape(token.punctuation_after, quote=False)
    return f'<span class="ipa-line-word el"{_preview_attributes(token, tone)}>{before}{orth}{after}</span>'


def _token_ipa_line_html(token: Token, tone: str, phenomena: dict[str, Any]) -> str:
    ipa = _render_segments(token.ipa, "ipa", phenomena)
    before = escape(token.punctuation_before, quote=False)
    after = escape(token.punctuation_after, quote=False)
    tone_class = phenomena["tones"].get(tone, {}).get("cssClass")
    if tone_class:
        ipa = f'<span class="{escape(tone_class, quote=True)}">{ipa}</span>'
    return f'<span class="ipa-line-word fl"{_preview_attributes(token, tone)}>{before}{ipa}{after}</span>'


def _boundary_html(token: Token, phenomena: dict[str, Any]) -> str:
    boundary = token.boundary_after
    pieces: list[str] = []
    if boundary.connected:
        definition = phenomena.get("boundaries", {}).get("linking", {})
        css_class = escape(definition.get("cssClass", ""), quote=True)
        marker = escape(definition.get("marker", ""), quote=False)
        label = escape(definition.get("label", "Linking"), quote=True)
        pieces.append(f'<span class="{css_class}" data-boundary="linking" aria-label="{label}" title="{label}">{marker}</span>')
    for name in boundary.phenomena:
        definition = phenomena["marks"].get(name, {})
        css_class = escape(definition.get("cssClass", ""), quote=True)
        text = definition.get("boundaryMarker", name)
        left_ipa = "".join(segment.value for segment in token.ipa)
        if name == "intrusion" and left_ipa.endswith(("j", "w")):
            text = left_ipa[-1]
        elif name == "gemination" and left_ipa.endswith("ː"):
            text = left_ipa[-2:]
        text = escape(text, quote=False)
        label = escape(f'{definition.get("label", name)}: [{text}]' if name in {"intrusion", "gemination"} else definition.get("label", name), quote=True)
        pieces.append(f'<span class="{css_class}" data-mark="{escape(name, quote=True)}" aria-label="{label}" title="{label}">{text}</span>')
    if not pieces:
        return ""
    return f'<span class="boundary-mark">{"".join(pieces)}</span>'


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
            boundary = _boundary_html(token, phenomena)
            if boundary:
                pieces.append(boundary)
    for note in block.notes:
        pieces.append(f'<span class="fnote">{escape(note, quote=False)}</span>')
    pieces.append("</div>")
    return Markup("\n".join(pieces))


def _full_block_html(block: Block, target: str, phenomena: dict[str, Any]) -> Markup:
    pieces = ['<p class="reading-full-paragraph">']
    if block.speaker:
        pieces.append(f'<span class="speaker">{escape(block.speaker, quote=False)}:</span>&#32;')
    for phrase_index, phrase in enumerate(block.phrases):
        if phrase_index:
            pieces.append("&#32;")
        if phrase.pause_before != "none":
            pause = escape(phrase.pause_before, quote=True)
            pieces.append(f'<span class="pause pause-{pause}" aria-label="pausa breve"> </span>')
        tone_index = _tone_index(phrase)
        for index, token in enumerate(phrase.tokens):
            if index:
                pieces.append("&#32;")
            tone = phrase.tone if index == tone_index else "none"
            if target == "orthography":
                pieces.append(_token_orthography_line_html(token, tone, phenomena))
            else:
                pieces.append(_token_ipa_line_html(token, tone, phenomena))
                boundary = _boundary_html(token, phenomena)
                if boundary:
                    pieces.append(boundary)
    pieces.append("</p>")
    if target == "ipa":
        for note in block.notes:
            pieces.append(f'<span class="fnote">{escape(note, quote=False)}</span>')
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
        "full_orthography": [_full_block_html(block, "orthography", phenomena) for block in reading.blocks],
        "full_ipa": [_full_block_html(block, "ipa", phenomena) for block in reading.blocks],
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


def _guide_sections(root: Path, phenomena: dict[str, Any]) -> list[dict[str, str]]:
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
        content.append({"id": slug, "route": f"guide/{slug}", "label": label, "html": sanitized})
    return content


def _legend_groups(phenomena: dict[str, Any]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    definitions = [(key, item) for key, item in phenomena["marks"].items()]
    definitions.extend((key, item) for key, item in phenomena.get("boundaries", {}).items())
    for key, definition in definitions:
        legend = definition.get("legend")
        if not legend:
            continue
        label = legend["group"]
        grouped.setdefault(label, []).append({"key": key, **definition, "legend": legend})
    return [{"label": label, "items": items} for label, items in grouped.items()]


def render_app(root: Path, readings: list[Reading], phenomena: dict[str, Any]) -> str:
    rendered_readings = [render_reading(item, phenomena) for item in sorted(readings, key=lambda r: r.metadata.order)]
    context = {
        "title": "Guía y Práctica de Fonética Inglesa",
        "subtitle": "Inglés Americano (GA) · ortografía, IPA, habla conectada y entonación",
        "css": _font_css(root) + _read_css(root, ["tokens.css", "phonetics.css", "common.css", "guide.css", "practice.css"]),
        "js": _read_js(root, ["common.js", "practice.js"]),
        "guide_sections": _guide_sections(root, phenomena),
        "readings": rendered_readings,
        "marks": phenomena["marks"],
        "legend_groups": _legend_groups(phenomena),
        "tones": {key: value for key, value in phenomena["tones"].items() if key != "none"},
        "preview_definitions": {
            **{key: {"label": definition["label"], "explanation": definition["legend"]["explanation"]}
               for key, definition in {**phenomena["marks"], **phenomena.get("boundaries", {})}.items() if "legend" in definition},
            **{f"tone-{key}": {"label": f"Entonación: {definition['label']}", "explanation": "Movimiento tonal de la palabra marcada."}
               for key, definition in phenomena["tones"].items() if key != "none"},
        },
    }
    return build_environment(root).get_template("app.html.j2").render(**context)
