"""Summarize explicit phonetic annotations and declared reading focus."""

from __future__ import annotations

import argparse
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
    args = parser.parse_args()

    from tools.build import ROOT, _load_sources
    from tools.diagnostics import format_diagnostic, has_errors

    phenomena, readings, diagnostics = _load_sources()
    for item in diagnostics:
        print(format_diagnostic(item, strict=args.strict), file=__import__("sys").stderr)
    if has_errors(diagnostics, strict=args.strict):
        return 1
    report = format_audit(readings, phenomena)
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
