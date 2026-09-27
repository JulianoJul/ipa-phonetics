"""Cross-file and semantic validation for readings and the guide source."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema
import yaml

from tools.models import Diagnostic, Reading, SourceLocation


def load_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Se esperaba un objeto YAML en {path}.")
    return value


def load_phenomena(path: Path) -> dict[str, Any]:
    data = load_yaml(path)
    data.setdefault("marks", {})
    data.setdefault("focus", {})
    data.setdefault("tones", {})
    return data


def validate_readings(
    readings: list[Reading],
    phenomena: dict[str, Any],
    schema_path: Path,
) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    ids: dict[str, Reading] = {}
    orders: dict[int, Reading] = {}
    focus_keys = set(phenomena.get("focus", {}))
    allowed_tones = set(phenomena.get("tones", {}))
    terminal = set(".,:;?!…—")

    for reading in readings:
        path = reading.source
        meta = reading.metadata
        for error in sorted(validator.iter_errors(reading.metadata_raw), key=lambda e: list(map(str, e.path))):
            diagnostics.append(Diagnostic("ERROR", "V001", SourceLocation(path, 2, 1), f"Metadatos inválidos: {error.message}"))
        if isinstance(meta.id, str) and meta.id:
            if meta.id in ids:
                diagnostics.append(Diagnostic("ERROR", "V002", SourceLocation(path, 2, 1), f'ID duplicado: "{meta.id}". También aparece en {ids[meta.id].source}.'))
            else:
                ids[meta.id] = reading
        if isinstance(meta.order, int) and meta.order:
            if meta.order in orders:
                diagnostics.append(Diagnostic("ERROR", "V003", SourceLocation(path, 2, 1), f'Orden duplicado: {meta.order}. También aparece en {orders[meta.order].source}.'))
            else:
                orders[meta.order] = reading
        if meta.level_min in ["A1", "A2", "B1", "B2", "C1", "C2"] and meta.level_max in ["A1", "A2", "B1", "B2", "C1", "C2"]:
            levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
            if levels.index(meta.level_min) > levels.index(meta.level_max):
                diagnostics.append(Diagnostic("ERROR", "V004", SourceLocation(path, 2, 1), "level.min no puede ser superior a level.max."))
        if isinstance(meta.focus, list):
            for item in meta.focus:
                if not isinstance(item, str) or item not in focus_keys:
                    diagnostics.append(Diagnostic("ERROR", "V005", SourceLocation(path, 2, 1), f'Fenómeno focus desconocido: "{item}".'))
        if meta.kind == "dialogue":
            for block in reading.blocks:
                if not block.speaker:
                    diagnostics.append(Diagnostic("ERROR", "V006", block.location or SourceLocation(path, 1), "Todos los bloques de un diálogo deben declarar speaker."))
                elif not block.speaker.strip():
                    diagnostics.append(Diagnostic("ERROR", "V007", block.location or SourceLocation(path, 1), "El nombre del hablante no puede estar vacío."))
        elif meta.kind == "reading":
            for block in reading.blocks:
                if block.speaker:
                    diagnostics.append(Diagnostic("WARNING", "V008", block.location or SourceLocation(path, 1), "El bloque declara speaker pero el tipo de lectura es reading."))
        if not reading.blocks:
            diagnostics.append(Diagnostic("ERROR", "V009", SourceLocation(path, 1), "La lectura no contiene bloques."))

        mark_names = set(phenomena.get("marks", {}))
        for block in reading.blocks:
            for phrase in block.phrases:
                if phrase.tone not in allowed_tones:
                    diagnostics.append(Diagnostic("ERROR", "V010", phrase.location or SourceLocation(path, 1), f'Tono no registrado: "{phrase.tone}".'))
                if not phrase.tokens:
                    diagnostics.append(Diagnostic("ERROR", "V011", phrase.location or SourceLocation(path, 1), "La frase no contiene tokens."))
                if isinstance(phrase.tone_target, int) and not (1 <= phrase.tone_target <= len(phrase.tokens)):
                    diagnostics.append(Diagnostic("ERROR", "V012", phrase.location or SourceLocation(path, 1), f"toneTarget={phrase.tone_target} está fuera del rango de {len(phrase.tokens)} tokens."))
                if phrase.tokens and phrase.tokens[-1].boundary_after == "link":
                    diagnostics.append(Diagnostic("ERROR", "V013", phrase.tokens[-1].location or SourceLocation(path, 1), "El linking no puede continuar fuera de una frase."))
                for token in phrase.tokens:
                    loc = token.location or SourceLocation(path, 1)
                    if not token.orthography or not "".join(seg.value for seg in token.orthography).strip():
                        diagnostics.append(Diagnostic("ERROR", "V014", loc, "Falta el texto escrito del token."))
                    if not token.ipa or not "".join(seg.value for seg in token.ipa).strip():
                        diagnostics.append(Diagnostic("ERROR", "V015", loc, "Falta la transcripción IPA del token."))
                    ipa_text = "".join(seg.value for seg in token.ipa)
                    if not token.punctuation_after and ipa_text and ipa_text[-1] in terminal:
                        diagnostics.append(Diagnostic("ERROR", "V016", loc, "La puntuación debe escribirse una sola vez después de '}'."))
                    if token.punctuation_after and ipa_text and ipa_text[-1] in terminal:
                        diagnostics.append(Diagnostic("ERROR", "V016", loc, "No repitas la puntuación dentro del IPA."))
                    for target_name, segments in (("orthography", token.orthography), ("ipa", token.ipa)):
                        for segment in segments:
                            for mark in segment.marks:
                                if mark not in mark_names:
                                    diagnostics.append(Diagnostic("ERROR", "V017", segment.location or loc, f'Marca no registrada: "{mark}".'))
                                elif target_name not in phenomena["marks"][mark].get("targets", []):
                                    diagnostics.append(Diagnostic("ERROR", "V018", segment.location or loc, f'La marca "{mark}" no está permitida en {target_name}.'))
    return diagnostics


def validate_guide_html(html: str, path: Path) -> list[Diagnostic]:
    """Perform a conservative post-render check on a sanitized guide fragment."""
    import re

    diagnostics: list[Diagnostic] = []
    if re.search(r"<\s*(script|style|iframe)\b", html, re.I):
        diagnostics.append(Diagnostic("ERROR", "G001", SourceLocation(path, 1), "La guía generada contiene una etiqueta no permitida."))
    if re.search(r"\son[a-z]+\s*=", html, re.I):
        diagnostics.append(Diagnostic("ERROR", "G002", SourceLocation(path, 1), "La guía generada contiene un manejador inline."))
    if "javascript:" in html.lower():
        diagnostics.append(Diagnostic("ERROR", "G003", SourceLocation(path, 1), "La guía generada contiene una URL javascript:."))
    return diagnostics
