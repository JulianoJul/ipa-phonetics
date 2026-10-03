"""Summarize explicit phonetic annotations and declared reading focus."""

from __future__ import annotations

import argparse
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from tools.models import Reading


SCOPES = ("orthography", "ipa", "boundary", "phrase")
TRACKED = (
    "flap",
    "glottalization",
    "assimilation",
    "elision",
    "yod-drop",
    "combination",
    "cluster",
    "linking",
)
DIPHTHONGS = ("aɪ", "eɪ", "ɔɪ", "aʊ", "oʊ")
IPA_VOWELS = set("aeiouæɑɒɔəɚɜɝɛɪʊʌɨɯɵœøɐɤɶɞ")
IPA_CONSONANTS = set("pbtdkɡgfvθðszʃʒhmnŋlrɹɾʔjwɫ") | {"tʃ", "dʒ"}


def _edge(text: str, *, first: bool) -> str:
    # Strip prosodic/phonetic modifiers, not consonants. Keep affricates whole.
    plain = "".join(char for char in text if char not in "ˈˌːˑ " and not unicodedata.combining(char))
    phones = re.findall(r"tʃ|dʒ|.", plain)
    return (phones[0] if first else phones[-1]) if phones else ""


def boundary_audit(reading: Reading) -> list[dict[str, str]]:
    """Inventory every adjacent token pair, including phrase/block transitions.

    Classifications describe the selected surface fragments. A shared Cː is
    classified by its explicit annotation, never guessed from spelling.
    """
    tokens = [(bi, pi, phrase, token) for bi, block in enumerate(reading.blocks, 1)
              for pi, phrase in enumerate(block.phrases, 1) for token in phrase.tokens]
    rows = []
    for left, right in zip(tokens, tokens[1:]):
        bi, pi, _, token = left
        rbi, rpi, rphrase, next_token = right
        lipa = "".join(seg.value for seg in token.ipa)
        ripa = "".join(seg.value for seg in next_token.ipa)
        lphone, rphone = _edge(lipa, first=False), _edge(ripa, first=True)
        boundary = token.boundary_after
        marks = (["linking"] if boundary.connected else []) + boundary.phenomena
        if bi != rbi:
            separation = "bloque"
        elif pi != rpi:
            separation = f"frase; pausa={rphrase.pause_before}"
        elif token.punctuation_after or next_token.punctuation_before:
            separation = "puntuación"
        else:
            separation = "interior"
        if "gemination" in marks:
            relation = "Cː compartida"
        elif lphone in IPA_CONSONANTS and rphone in IPA_CONSONANTS:
            relation = "C=C" if lphone == rphone else "C≠C"
        elif lphone in IPA_CONSONANTS and rphone in IPA_VOWELS:
            relation = "C→V"
        elif lphone in IPA_VOWELS and rphone in IPA_CONSONANTS:
            relation = "V→C"
        elif lphone in IPA_VOWELS and rphone in IPA_VOWELS:
            relation = "V→V"
        else:
            relation = "revisión manual"
        if separation != "interior":
            observation = "No inferir continuidad a través de esta separación."
        elif "gemination" in marks:
            observation = "Duración seleccionada; C escrita una sola vez."
        elif "intrusion" in marks:
            observation = "Glide seleccionado en el fragmento izquierdo."
        elif relation == "C=C":
            observation = "Consonantes iguales; geminación no seleccionada."
        elif relation == "C≠C" and "combination" not in marks:
            observation = "Consonantes distintas; combination no seleccionada."
        elif not marks:
            observation = "Sin marca didáctica; no implica pausa."
        else:
            observation = "Marca explícita en la realización seleccionada."
        rows.append({
            "position": f"{bi}.{pi} → {rbi}.{rpi}",
            "line": str(token.location.line) if token.location else "—",
            "text": " ".join("".join(seg.value for seg in word.orthography) for word in (token, next_token)),
            "ipa": f"{lipa} # {ripa}", "edges": f"{lphone} # {rphone}",
            "relation": relation, "separation": separation,
            "marks": ", ".join(marks) or "—", "observation": observation,
        })
    return rows


def format_boundary_audit(readings: list[Reading]) -> str:
    lines = ["# Auditoría mecánica de todos los límites palabra → palabra", "",
             "Generado con `make audit-boundaries`. Los índices son bloque.frase (desde 1).",
             "Se incluyen transiciones de frase y bloque dentro de cada lectura, sin inferir continuidad.",
             "Los bordes se extraen del IPA superficial: una C compartida puede estar asignada al token anterior.",
             "`C=C` sin marca es una posibilidad, no una geminación realizada; `C≠C` no obliga a marcar combination.",
             "Las marcas son ejemplos didácticos seleccionados. Este inventario no valida pronunciaciones de diccionario.", ""]
    total = 0
    for reading in sorted(readings, key=lambda item: item.metadata.order):
        rows = boundary_audit(reading)
        total += len(rows)
        counts = Counter(row["relation"] for row in rows)
        lines.extend([f"## {reading.metadata.nav_title}", "", f"Fuente: `{reading.source.name}` · {len(rows)} límites.",
                      " · ".join(f"{key}: {value}" for key, value in sorted(counts.items())), "",
                      "| Bloque.frase | Línea | Palabras | IPA seleccionado | Bordes | Relación | Separación | Marcas | Observación |",
                      "|---|---|---|---|---|---|---|---|---|"])
        for row in rows:
            cells = [row[key].replace("|", "&#124;") for key in ("position", "line", "text", "ipa", "edges", "relation", "separation", "marks", "observation")]
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    lines.append(f"Total: **{total} límites** inventariados.")
    return "\n".join(lines) + "\n"


def reading_audit(reading: Reading, phenomena: dict[str, Any]) -> dict[str, Counter]:
    """Count explicit mark occurrences by scope, plus focus-coverage evidence."""
    direct: dict[str, Counter] = defaultdict(Counter)
    groups: dict[str, Counter] = defaultdict(Counter)
    focus: Counter = Counter()

    def add_mark(name: str, scope: str) -> None:
        direct[name][scope] += 1
        definition = phenomena.get("marks", {}).get(name, {})
        group = definition.get("auditGroup", name)
        groups[group][scope] += 1
        focus_key = definition.get("focusKey", group)
        if focus_key in phenomena.get("focus", {}):
            focus[focus_key] += 1

    for block in reading.blocks:
        for phrase in block.phrases:
            if phrase.tone != "none":
                groups["intonation"]["phrase"] += 1
                focus["intonation"] += 1
            for token in phrase.tokens:
                for segment in token.orthography:
                    for name in segment.marks:
                        add_mark(name, "orthography")
                # A single annotated sound can be split into adjacent segments
                # when one part carries another mark (e.g. /k/ + /t̚/ in /kt̚/).
                # Count the contiguous span once, not once per segment.
                preceding: set[str] = set()
                for segment in token.ipa:
                    current = set(segment.marks)
                    for name in current - preceding:
                        add_mark(name, "ipa")
                    preceding = current
                ipa = "".join(segment.value for segment in token.ipa)
                schwas = ipa.count("ə")
                diphthongs = sum(ipa.count(symbol) for symbol in DIPHTHONGS)
                if schwas:
                    groups["schwa"]["ipa"] += schwas
                    focus["schwa"] += schwas
                if diphthongs:
                    groups["diphthongs"]["ipa"] += diphthongs
                    focus["diphthongs"] += diphthongs

                boundary = token.boundary_after
                if boundary.connected:
                    boundary_definition = phenomena.get("boundaries", {}).get("linking", {})
                    groups["linking"]["boundary"] += 1
                    focus_key = boundary_definition.get("focusKey", "linking")
                    if focus_key in phenomena.get("focus", {}):
                        focus[focus_key] += 1
                for name in boundary.phenomena:
                    add_mark(name, "boundary")

    for name, counts in groups.items():
        if name in phenomena.get("focus", {}) and focus[name] == 0:
            focus[name] = sum(counts.values())
    return {"marks": direct, "phenomena": groups, "focus": focus}


def audit_readings(readings: list[Reading], phenomena: dict[str, Any]) -> dict[str, dict[str, Counter]]:
    return {reading.metadata.id: reading_audit(reading, phenomena) for reading in readings}


def coverage_violations(readings: list[Reading], phenomena: dict[str, Any]) -> list[str]:
    audits = audit_readings(readings, phenomena)
    issues: list[str] = []
    for name, target in phenomena.get("auditTargets", {}).items():
        values = [report["focus"].get(name, 0) for report in audits.values()]
        total = sum(values)
        reading_count = sum(value > 0 for value in values)
        minimum = target.get("minimum", 0)
        minimum_readings = target.get("minimumReadings", 0)
        if total < minimum:
            issues.append(f"{name}: {total} ejemplo(s), mínimo {minimum}.")
        if reading_count < minimum_readings:
            issues.append(f"{name}: aparece en {reading_count} lectura(s), mínimo {minimum_readings}.")
    return issues


def _total(counts: Counter | None) -> int:
    return sum(counts.values()) if counts else 0


def format_audit(readings: list[Reading], phenomena: dict[str, Any]) -> str:
    audits = audit_readings(readings, phenomena)
    ordered = sorted(readings, key=lambda item: item.metadata.order)
    focus_labels = phenomena.get("focus", {})
    names = list(dict.fromkeys([*TRACKED, *focus_labels.keys()]))
    headers = ["Fenómeno", *(reading.metadata.nav_title for reading in ordered), "Total", "Lecturas"]
    rows = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for name in names:
        if name not in focus_labels and name not in TRACKED:
            continue
        values = [
            audits[reading.metadata.id]["focus"].get(name, 0)
            for reading in ordered
        ]
        total = sum(values)
        row_label = focus_labels.get(name, name)
        rows.append("| " + " | ".join([row_label, *(str(value) for value in values), str(total), str(sum(value > 0 for value in values))]) + " |")

    rows.extend(["", "Conteo explícito por alcance (no incluye indicadores derivados de IPA):", ""])
    scope_headers = ["Marca", "Lectura", *SCOPES]
    rows.extend(["| " + " | ".join(scope_headers) + " |", "|" + "|".join(["---"] * len(scope_headers)) + "|"])
    mark_names = sorted({name for report in audits.values() for name in report["marks"]})
    for mark in mark_names:
        for reading in ordered:
            counts = audits[reading.metadata.id]["marks"].get(mark, Counter())
            if not _total(counts):
                continue
            rows.append("| " + " | ".join([mark, reading.metadata.nav_title, *(str(counts.get(scope, 0)) for scope in SCOPES)]) + " |")
    rows.extend(["", "Focos declarados sin ejemplos: "])
    empty = []
    for reading in ordered:
        actual = audits[reading.metadata.id]["focus"]
        for key in reading.metadata.focus:
            if actual.get(key, 0) == 0:
                empty.append(f"{reading.metadata.nav_title}: {focus_labels.get(key, key)}")
    rows.append("- Ninguno." if not empty else "- " + "\n- ".join(empty))
    return "\n".join(rows) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Audita marcas fonéticas, alcances y focos declarados.")
    parser.add_argument("--output", type=Path, help="Guarda también la tabla en este archivo Markdown.")
    parser.add_argument("--strict", action="store_true", help="Convierte advertencias de validación en errores y aplica mínimos de cobertura.")
    parser.add_argument("--boundaries", action="store_true", help="Inventaría todos los límites palabra → palabra sin añadir marcas.")
    args = parser.parse_args()

    from tools.build import ROOT, _load_sources
    from tools.diagnostics import format_diagnostic, has_errors

    phenomena, readings, diagnostics = _load_sources()
    for item in diagnostics:
        print(format_diagnostic(item, strict=args.strict), file=__import__("sys").stderr)
    if has_errors(diagnostics, strict=args.strict):
        return 1
    report = format_boundary_audit(readings) if args.boundaries else format_audit(readings, phenomena)
    print(report, end="")
    violations = coverage_violations(readings, phenomena)
    if violations:
        for message in violations:
            print(f"ERROR A001 {message}", file=__import__("sys").stderr)
        return 1
    if args.output:
        destination = args.output if args.output.is_absolute() else ROOT / args.output
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(report, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
