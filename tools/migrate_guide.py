"""One-time extraction of the guide source and examples from the audited files."""

from __future__ import annotations

import re
from pathlib import Path

from tools.migrate_legacy import Node, TreeParser


ROOT = Path(__file__).resolve().parents[1]
_LEGACY_MD = ROOT / "legacy" / "guia_completa_ingles_v3.md"
_LEGACY_HTML = ROOT / "legacy" / "guia_fonetica_ingles_2_auditada.html"
SOURCE_MD = _LEGACY_MD if _LEGACY_MD.exists() else ROOT / "guia_completa_ingles_v3.md"
SOURCE_HTML = _LEGACY_HTML if _LEGACY_HTML.exists() else ROOT / "guia_fonetica_ingles_2_auditada.html"
DESTINATION = ROOT / "content" / "guide"


def split_guide() -> dict[str, str]:
    lines = SOURCE_MD.read_text(encoding="utf-8").splitlines()
    part1 = next(i for i, line in enumerate(lines) if line.startswith("## PARTE 1:"))
    part2 = next(i for i, line in enumerate(lines) if line.startswith("## PARTE 2:"))
    part3 = next(i for i, line in enumerate(lines) if line.startswith("## PARTE 3:"))
    appendix = next(i for i, line in enumerate(lines) if line.startswith("## Apéndice:"))
    prosody = next(i for i, line in enumerate(lines) if line.startswith("### 1. Suprasegmentales:"))
    consonants = next(i for i, line in enumerate(lines) if line.startswith("### 2. Transformaciones Consonánticas"))
    intro = "\n".join(lines[:part1]).strip()
    phonics = "\n".join(lines[:part2]).strip()
    speech = "\n".join(lines[part2:prosody] + lines[consonants:part3]).strip()
    entonation = "# Entonación, ritmo y acento\n\n" + "\n".join(lines[prosody + 1 : consonants]).strip()
    reference = "\n".join(lines[part3:]).strip()
    # The original part title and introduction belong only to the matching tab.
    speech = speech.replace("## PARTE 2: Fonética Avanzada del Habla Americana (General American)", "# Fonética del habla americana\n\nGeneral American (GA).", 1)
    phonics = intro + "\n\n" + phonics
    return {
        "01-phonics.md": phonics,
        "02-habla-americana.md": speech,
        "03-entonacion.md": entonation,
        "05-referencia-ipa.md": reference,
    }


def examples_from_html() -> str:
    parser = TreeParser()
    parser.feed(SOURCE_HTML.read_text(encoding="utf-8"))
    panel = next(item for item in parser.root.find_all("section") if item.attrs.get("id") == "tab-ejemplos")
    output = ["# Ejemplos de pronunciación conectada", "", "Estos ejemplos combinan transcripción fonémica, realizaciones frecuentes y contexto prosódico. Las pronunciaciones pueden variar entre hablantes de General American.", ""]
    cards = panel.find_all("div", "ex-box")
    for card in cards:
        heading = next((item.text().strip() for item in card.find_all("div") if "ex-head" in item.classes()), "Ejemplo")
        output.extend([f"## {heading}", ""])
        for row in card.find_all("div", "ex-row"):
            label = next((item.text().strip() for item in row.find_all("strong")), "")
            children = [item for item in row.children if not (isinstance(item, Node) and item.tag == "strong")]
            value = "".join(item.text() if isinstance(item, Node) else item for item in children).strip()
            if label == "GA natural":
                phon_line = next((item for item in row.find_all("div") if "phon-line" in item.classes()), None)
                if phon_line:
                    value = " ".join(phon_line.text().split())
            if value:
                if label == "GA natural" or label == "Forma cuidadosa":
                    output.extend([f"**{label}:**", "", f"`{value}`", ""])
                else:
                    output.extend([f"**{label}:** {value}", ""])
        notes = next((item for item in card.find_all("ul") if "ex-notes" in item.classes()), None)
        if notes:
            output.append("**Notas de pronunciación:**")
            for item in notes.find_all("li"):
                output.append(f"- {item.text().strip()}")
            output.append("")
    return "\n".join(output).rstrip()


def main() -> None:
    DESTINATION.mkdir(parents=True, exist_ok=True)
    sources = split_guide()
    sources["04-ejemplos.md"] = examples_from_html()
    for name, content in sources.items():
        (DESTINATION / name).write_text(content.rstrip() + "\n", encoding="utf-8")
        print(f"content/guide/{name}: {len(content.splitlines())} líneas")


if __name__ == "__main__":
    main()
