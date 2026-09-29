"""Cross-file and semantic validation for readings and the guide source."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import jsonschema
import yaml

from tools.models import Diagnostic, Reading, SourceLocation
from tools.audit_phonetics import reading_audit


REVIEWABLE_FOCUS = {"flap", "glottalization", "assimilation", "elision", "yod-drop", "combination", "cluster", "intrusion", "gemination", "unreleased-stop"}
IPA_VOWELS = set("aeiouæɑɒɔəɚɜɝɛɪʊʌɨɯɵœøɐɤɶɞ")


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
    data.setdefault("boundaries", {})
    return data


def validate_phenomena(phenomena: dict[str, Any], path: Path) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    valid_scopes = {"orthography", "ipa", "boundary", "phrase"}
    definitions = [
        ("marks", key, value)
        for key, value in phenomena.get("marks", {}).items()
    ] + [
        ("boundaries", key, value)
        for key, value in phenomena.get("boundaries", {}).items()
    ]
    for registry, key, definition in definitions:
        location = SourceLocation(path, 1)
        targets = definition.get("targets", ["boundary"] if registry == "boundaries" else [])
        if not isinstance(targets, list) or not targets or not set(targets) <= valid_scopes:
            diagnostics.append(Diagnostic("ERROR", "V030", location, f'El fenómeno "{key}" tiene alcances inválidos.'))
        if not definition.get("cssClass") or not definition.get("label"):
            diagnostics.append(Diagnostic("ERROR", "V031", location, f'El fenómeno "{key}" necesita cssClass y label.'))
        legend = definition.get("legend")
        if not isinstance(legend, dict) or not all(str(legend.get(name, "")).strip() for name in ("group", "text", "explanation")):
            diagnostics.append(Diagnostic("ERROR", "V032", location, f'El fenómeno "{key}" necesita grupo, muestra y explicación de leyenda explícitos.'))
    return diagnostics


def _ipa_edge(segments: list[Any], *, first: bool) -> str:
    text = "".join(segment.value for segment in segments)
    text = text.replace("ˈ", "").replace("ˌ", "").replace("ː", "").replace("̚", "").strip()
    if not text:
        return ""
    return text[0] if first else text[-1]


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
        audit = reading_audit(reading, phenomena)
        if isinstance(meta.focus, list):
            for item in meta.focus:
                if isinstance(item, str) and item in focus_keys and audit["focus"].get(item, 0) == 0:
                    diagnostics.append(Diagnostic("WARNING", "V021", SourceLocation(path, 2, 1), f'El foco "{item}" está declarado, pero no tiene ejemplos detectables en la lectura.'))
        for item in sorted(REVIEWABLE_FOCUS):
            if isinstance(meta.focus, list) and item not in meta.focus and sum(audit["phenomena"].get(item, {}).values()):
                diagnostics.append(Diagnostic("WARNING", "V022", SourceLocation(path, 2, 1), f'La lectura contiene "{item}" pero no lo declara en focus.'))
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
                for token_index, token in enumerate(phrase.tokens):
                    loc = token.location or SourceLocation(path, 1)
                    boundary = token.boundary_after
                    if boundary.connected and token_index == len(phrase.tokens) - 1:
                        diagnostics.append(Diagnostic("ERROR", "V013", boundary.location or loc, "El linking no puede continuar fuera de una frase."))
                    if boundary.connected and token.punctuation_after:
                        diagnostics.append(Diagnostic("ERROR", "V025", boundary.location or loc, "La puntuación impide marcar linking en este límite."))
                    if boundary.phenomena and token_index == len(phrase.tokens) - 1:
                        diagnostics.append(Diagnostic("ERROR", "V019", boundary.location or loc, "El fenómeno de límite necesita un token a la derecha."))
                    for mark in boundary.phenomena:
                        if mark not in mark_names:
                            diagnostics.append(Diagnostic("ERROR", "V017", boundary.location or loc, f'Marca de límite no registrada: "{mark}".'))
                        elif "boundary" not in phenomena["marks"][mark].get("targets", []):
                            diagnostics.append(Diagnostic("ERROR", "V018", boundary.location or loc, f'La marca "{mark}" no está permitida en un límite.'))
                        elif mark in {"combination", "intrusion", "gemination"} and not boundary.connected:
                            diagnostics.append(Diagnostic("ERROR", "V020", boundary.location or loc, f'La marca "{mark}" requiere un límite conectado con "~".'))
                        elif mark == "combination" and token_index + 1 < len(phrase.tokens):
                            left = _ipa_edge(token.ipa, first=False)
                            right = _ipa_edge(phrase.tokens[token_index + 1].ipa, first=True)
                            if not left or not right or left in IPA_VOWELS or right in IPA_VOWELS or left == right:
                                diagnostics.append(Diagnostic("ERROR", "V024", boundary.location or loc, "La combinación requiere consonantes distintas conservadas a ambos lados del límite."))
                        elif mark == "intrusion" and token_index + 1 < len(phrase.tokens):
                            left_ipa = "".join(segment.value for segment in token.ipa).replace("ˈ", "").replace("ˌ", "")
                            right = _ipa_edge(phrase.tokens[token_index + 1].ipa, first=True)
                            if not re.search(r"[aeiouæɑɒɔəɚɜɝɛɪʊʌɨɯɵœøɐɤ](?:ː)?[jw]$", left_ipa) or right not in IPA_VOWELS:
                                diagnostics.append(Diagnostic("ERROR", "V026", boundary.location or loc, "La intrusión requiere un [j] o [w] tras vocal en el IPA izquierdo y una vocal inicial en el derecho."))
                        elif mark == "gemination" and token_index + 1 < len(phrase.tokens):
                            left_ipa = "".join(segment.value for segment in token.ipa)
                            right_token = phrase.tokens[token_index + 1]
                            left_orth = "".join(segment.value for segment in token.orthography).lower()
                            right_orth = "".join(segment.value for segment in right_token.orthography).lower()
                            first_right_ipa = _ipa_edge(right_token.ipa, first=True)
                            if not (re.search(r"([ptkbdgfszmnŋl])ː$", left_ipa)
                                    and left_orth and right_orth and left_orth[-1] == right_orth[0] == left_ipa[-2]
                                    and first_right_ipa != left_ipa[-2]):
                                diagnostics.append(Diagnostic("ERROR", "V027", boundary.location or loc, "La geminación requiere consonantes iguales en la grafía, [Cː] en el IPA izquierdo y ninguna segunda C en el derecho."))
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
                                elif mark.startswith("glottal-") and "ʔ" not in segment.value:
                                    diagnostics.append(Diagnostic("ERROR", "V023", segment.location or loc, f'La marca "{mark}" requiere que [ʔ] esté escrito explícitamente en el IPA.'))
                                elif mark == "glottal-reinforcement" and "t" not in segment.value:
                                    diagnostics.append(Diagnostic("ERROR", "V023", segment.location or loc, "El refuerzo glotal requiere que [ʔ] y [t] estén escritos en el IPA."))
                                elif mark == "unreleased-stop" and not re.fullmatch(r"[ptk]̚", segment.value):
                                    diagnostics.append(Diagnostic("ERROR", "V028", segment.location or loc, "La oclusiva sin liberación debe marcar exactamente [p̚], [t̚] o [k̚] en el IPA."))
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
