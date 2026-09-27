"""One-time converter from the audited practice HTML to ``.phon.md`` sources."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
_LEGACY_INPUT = ROOT / "legacy" / "practica_lectura_fonetica_v4_auditada.html"
INPUT = _LEGACY_INPUT if _LEGACY_INPUT.exists() else ROOT / "practica_lectura_fonetica_v4_auditada.html"
OUT = ROOT / "content" / "readings"
CLASS_TO_MARK = {
    "sp-stress": "stress",
    "sp-weak": "weak-form",
    "sp-tense": "tense",
    "sp-lax": "lax",
    "sp-rhotic": "rhotic",
    "sp-yod": "yod-drop",
    "sp-flap": "flap",
    "sp-glot": "glottal",
    "sp-elision": "elision",
    "sp-assim": "assimilation",
    "sp-comb": "combination",
    "int-nucleus": "nucleus",
}
CLASS_TO_TONE = {
    "int-fall": "fall",
    "int-rise": "rise",
    "int-fr": "fall-rise",
    "int-lvl": "level",
    "int-hr": "high-rise",
}
PUNCTUATION = set(".,:;?!…—")


@dataclass
class Node:
    tag: str
    attrs: dict[str, str]
    children: list["Node | str"] = field(default_factory=list)

    def classes(self) -> set[str]:
        return set(self.attrs.get("class", "").split())

    def find_all(self, tag: str | None = None, class_name: str | None = None) -> list["Node"]:
        found = []
        for child in self.children:
            if not isinstance(child, Node):
                continue
            if (tag is None or child.tag == tag) and (class_name is None or class_name in child.classes()):
                found.append(child)
            found.extend(child.find_all(tag, class_name))
        return found

    def text(self) -> str:
        return "".join(child.text() if isinstance(child, Node) else child for child in self.children)


class TreeParser(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("document", {})
        self.stack = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Node(tag, {key: value or "" for key, value in attrs})
        self.stack[-1].children.append(node)
        if tag not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data: str) -> None:
        self.stack[-1].children.append(data)


def _marked_leaves(node: Node, inherited: tuple[str, ...] = ()) -> tuple[list[tuple[str, tuple[str, ...]]], set[str], bool]:
    leaves: list[tuple[str, tuple[str, ...]]] = []
    tones: set[str] = set()
    link = False
    for child in node.children:
        if isinstance(child, str):
            if child:
                leaves.append((child, inherited))
            continue
        classes = child.classes()
        for css, tone in CLASS_TO_TONE.items():
            if css in classes:
                tones.add(tone)
        if "sp-link" in classes:
            link = True
            continue
        marks = list(inherited)
        for css, mark in CLASS_TO_MARK.items():
            if css in classes and mark not in marks:
                marks.append(mark)
        child_leaves, child_tones, child_link = _marked_leaves(child, tuple(marks))
        leaves.extend(child_leaves)
        tones.update(child_tones)
        link = link or child_link
    return leaves, tones, link


def _escape_source(value: str) -> str:
    return "".join("\\" + char if char in "{}[]:+~\\" else char for char in value)


def _serialize_leaves(leaves: list[tuple[str, tuple[str, ...]]]) -> str:
    merged: list[tuple[str, tuple[str, ...]]] = []
    for value, marks in leaves:
        if merged and merged[-1][1] == marks:
            merged[-1] = (merged[-1][0] + value, marks)
        else:
            merged.append((value, marks))
    result = []
    for value, marks in merged:
        escaped = _escape_source(value)
        result.append(f"[{'+'.join(marks)}:{escaped}]" if marks else escaped)
    return "".join(result)


def _strip_trailing_punctuation(leaves: list[tuple[str, tuple[str, ...]]]) -> tuple[list[tuple[str, tuple[str, ...]]], str]:
    result = list(leaves)
    punctuation = ""
    while result:
        value, marks = result[-1]
        if not value:
            result.pop()
            continue
        # Do not treat an apostrophe in a contraction as punctuation.
        if value[-1] not in PUNCTUATION and value[-1] not in "”’\"":
            break
        punctuation = value[-1] + punctuation
        result[-1] = (value[:-1], marks)
        if not result[-1][0]:
            result.pop()
    return result, punctuation


def _token(node: Node) -> tuple[str, str, str, str, bool, str]:
    english = next((item for item in node.find_all("span") if "el" in item.classes()), None)
    phonetic = next((item for item in node.find_all("span") if "fl" in item.classes()), None)
    if not english or not phonetic:
        return "", "", "", "none", False, ""
    orth_leaves, _, _ = _marked_leaves(english)
    ipa_leaves, tones, has_link = _marked_leaves(phonetic)
    orth_leaves, punctuation = _strip_trailing_punctuation(orth_leaves)
    ipa_leaves, _ipa_punctuation = _strip_trailing_punctuation(ipa_leaves)
    tone = sorted(tones)[0] if tones else "none"
    return _serialize_leaves(orth_leaves), _serialize_leaves(ipa_leaves), punctuation, tone, has_link, english.text()


def _phrase_line(tokens: list[tuple[str, str, str, str, bool, str]]) -> str:
    output = []
    for index, (orth, ipa, punct, _tone, linked, _plain) in enumerate(tokens):
        if index:
            previous_link = tokens[index - 1][4]
            output.append("~" if previous_link else " ")
        output.append(f"{orth}{{{ipa}}}{punct}")
    return "".join(output)


def _build_blocks(section: Node) -> list[str]:
    block_texts: list[str] = []
    for rp in section.find_all("div", "rp"):
        speaker_node = next((item for item in rp.find_all("span") if "speaker" in item.classes()), None)
        speaker = re.sub(r":\s*$", "", speaker_node.text()).strip() if speaker_node else None
        notes = [item.text().strip() for item in rp.find_all("span") if "fnote" in item.classes()]
        phrases: list[tuple[str, str, list[tuple[str, str, str, str, bool, str]]]] = []
        current: list[tuple[str, str, str, str, bool, str]] = []
        pending_pause = "none"
        direct_children = rp.children
        for child in direct_children:
            if not isinstance(child, Node):
                continue
            classes = child.classes()
            if child.tag == "span" and "pause" in classes:
                if current:
                    tone = next((token[3] for token in reversed(current) if token[3] != "none"), "none")
                    phrases.append((pending_pause, tone, current))
                    current = []
                pending_pause = "short"
            elif child.tag == "span" and "wt" in classes:
                token = _token(child)
                if not token[0] and not token[1]:
                    continue
                current.append(token)
                punctuation = token[2]
                if token[3] != "none" or any(mark in punctuation for mark in ".?!…"):
                    tone = next((item[3] for item in reversed(current) if item[3] != "none"), "none")
                    phrases.append((pending_pause, tone, current))
                    current = []
                    pending_pause = "none"
            # .speaker and .fnote are handled separately, not phonetic tokens.
        if current:
            tone = next((token[3] for token in reversed(current) if token[3] != "none"), "none")
            phrases.append((pending_pause, tone, current))
        if not phrases:
            continue
        lines = [f'::: block speaker="{speaker}"' if speaker else "::: block"]
        pause_for_phrase = "none"
        for pause_before, tone, tokens in phrases:
            attrs = f"tone={tone}"
            if pause_before != "none":
                attrs += f" pauseBefore={pause_before}"
            lines.append(f"@phrase {attrs}")
            lines.append(_phrase_line(tokens))
        for note in notes:
            lines.append(f"@note {note}")
        lines.append(":::")
        block_texts.append("\n".join(lines))
    return block_texts


CONFIG = {
    "daily": (10, "reading", "Daily Life", "A2", "B1", "daily-routine", "Rutina diaria", ["schwa", "flap", "weak-form"]),
    "science": (20, "reading", "Science", "B1", "B2", "popular-science", "Ciencia popular", ["stress", "schwa", "yod-drop"]),
    "travel": (30, "reading", "Travel", "A2", "B1", "travel", "Viajes", ["diphthongs", "rhotic", "linking"]),
    "story": (40, "reading", "Short Story", "B1", "B2", "narrative", "Narrativa", ["suffix-ed", "glottal", "intonation"]),
    "dialogue": (50, "dialogue", "Dialogue", "A2", "B1", "conversation", "Conversación", ["assimilation", "weak-form", "intonation"]),
}


def _yaml_header(meta: dict) -> str:
    dumped = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000).rstrip()
    return f"---\n{dumped}\n---\n"


def migrate() -> None:
    parser = TreeParser()
    parser.feed(INPUT.read_text(encoding="utf-8"))
    sections = {item.attrs.get("id", "").removeprefix("tab-"): item for item in parser.root.find_all("section", "tab-panel")}
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, (order, kind, nav, min_level, max_level, topic_id, topic_label, focus) in CONFIG.items():
        section = sections[slug]
        heading = next(iter(section.find_all("h2")), None)
        title_text = heading.text().strip() if heading else nav
        if " — " in title_text:
            title, subtitle = title_text.split(" — ", 1)
        else:
            title, subtitle = title_text, ""
        info = next((item for item in section.find_all("div") if "info-box" in item.classes()), None)
        instructions = re.sub(r"^Qué practicar:\s*", "", info.text().strip()) if info else f"Practica los fenómenos indicados: {', '.join(focus)}."
        meta = {
            "schemaVersion": 1,
            "id": f"daily-life" if slug == "daily" else slug,
            "order": order,
            "kind": kind,
            "navTitle": nav,
            "title": title,
            "subtitle": subtitle,
            "level": {"min": min_level, "max": max_level},
            "topic": {"id": topic_id, "label": topic_label},
            "focus": focus,
            "instructions": instructions,
        }
        blocks = _build_blocks(section)
        contents = _yaml_header(meta) + "\n\n".join(blocks) + "\n"
        outpath = OUT / f"{meta['id']}.phon.md"
        outpath.write_text(contents, encoding="utf-8")
        print(f"{outpath.relative_to(ROOT)}: {len(blocks)} bloques, {len(contents.splitlines())} líneas")


if __name__ == "__main__":
    migrate()
