"""Markdown rendering and HTML allow-list sanitizing for guide fragments."""

from __future__ import annotations

from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path

import markdown
from markupsafe import Markup


ALLOWED_TAGS = {
    "p", "h1", "h2", "h3", "h4", "h5", "h6", "hr", "ul", "ol", "li",
    "table", "thead", "tbody", "tfoot", "tr", "th", "td", "blockquote",
    "pre", "code", "strong", "em", "span", "br", "div", "del", "sup", "sub",
}
VOID_TAGS = {"hr", "br"}
STRUCTURAL_CLASSES = {"lex", "ipa", "pair", "vs", "phon-line", "ex-box", "ex-head", "ex-body", "ex-row", "ex-notes", "box", "tip", "warn", "tw", "two-col", "int-strip", "int-strip-item"}


class AllowListSanitizer(HTMLParser):
    def __init__(self, classes: set[str]):
        super().__init__(convert_charrefs=False)
        self.classes = classes | STRUCTURAL_CLASSES
        self.output: list[str] = []
        self.stack: list[str | None] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in ALLOWED_TAGS:
            self.stack.append(None)
            return
        safe_attrs: list[str] = []
        for name, value in attrs:
            if name == "class" and value:
                valid = [item for item in value.split() if item in self.classes]
                if valid:
                    safe_attrs.append(f'class="{escape(" ".join(valid), quote=True)}"')
        attr_text = (" " + " ".join(safe_attrs)) if safe_attrs else ""
        self.output.append(f"<{tag}{attr_text}>")
        self.stack.append(None if tag in VOID_TAGS else tag)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if not self.stack:
            return
        opened = self.stack.pop()
        if opened and opened == tag and tag not in VOID_TAGS:
            self.output.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        self.output.append(escape(data, quote=False))

    def handle_entityref(self, name: str) -> None:
        self.output.append(escape(unescape(f"&{name};"), quote=False))

    def handle_charref(self, name: str) -> None:
        self.output.append(escape(unescape(f"&#{name};"), quote=False))

    def handle_comment(self, data: str) -> None:
        return

    def sanitized(self) -> str:
        while self.stack:
            opened = self.stack.pop()
            if opened and opened not in VOID_TAGS:
                self.output.append(f"</{opened}>")
        return "".join(self.output)


def render_guide_markdown(path: Path, markdown_text: str, known_classes: set[str]) -> Markup:
    rendered = markdown.markdown(
        markdown_text,
        extensions=["tables", "fenced_code", "sane_lists"],
        output_format="html5",
    )
    sanitizer = AllowListSanitizer(known_classes)
    sanitizer.feed(rendered)
    sanitizer.close()
    return Markup(sanitizer.sanitized())
