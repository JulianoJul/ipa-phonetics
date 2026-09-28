"""Parser for the small, explicit ``.phon.md`` reading format."""

from __future__ import annotations

import shlex
import unicodedata
from pathlib import Path
from typing import Any

import yaml

from tools.models import Boundary, Block, Diagnostic, Phrase, Reading, ReadingMetadata, Segment, SourceLocation, Token


TONES = {"none", "fall", "rise", "fall-rise", "level", "high-rise"}
PAUSES = {"none", "short", "medium"}
CEFR = ["A1", "A2", "B1", "B2", "C1", "C2"]
OPENING_PUNCTUATION = "\"'“‘(«"
CLOSING_PUNCTUATION = ",.:;?!…—\"'”’)]»"
ALLOWED_ESCAPES = set("{}[]:+~\\")


class ParseFailure(ValueError):
    def __init__(self, code: str, message: str, column: int, suggestion: str | None = None):
        super().__init__(message)
        self.code = code
        self.column = column
        self.suggestion = suggestion


def _loc(path: Path, line: int, column: int = 1) -> SourceLocation:
    return SourceLocation(path=path, line=line, column=column)


def _read_front_matter(text: str, path: Path) -> tuple[dict[str, Any], list[str], list[Diagnostic]]:
    lines = text.splitlines()
    diagnostics: list[Diagnostic] = []
    if not lines or lines[0].strip() != "---":
        diagnostics.append(Diagnostic("ERROR", "P001", _loc(path, 1), "Falta el front matter YAML inicial (---)."))
        return {}, lines, diagnostics
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        diagnostics.append(Diagnostic("ERROR", "P002", _loc(path, 1), "El front matter YAML no tiene cierre (---)."))
        return {}, [], diagnostics
    try:
        metadata = yaml.safe_load("\n".join(lines[1:end])) or {}
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        line = (mark.line + 2) if mark else 2
        col = (mark.column + 1) if mark else 1
        diagnostics.append(Diagnostic("ERROR", "P003", _loc(path, line, col), f"YAML inválido: {exc}"))
        metadata = {}
    if not isinstance(metadata, dict):
        diagnostics.append(Diagnostic("ERROR", "P004", _loc(path, 2), "El front matter debe ser un objeto YAML."))
        metadata = {}
    return metadata, lines[end + 1 :], diagnostics


def _parse_marked_text(
    raw: str,
    *,
    path: Path,
    line: int,
    column: int,
    target: str,
    mark_definitions: dict[str, dict[str, Any]],
) -> list[Segment]:
    segments: list[Segment] = []
    plain: list[str] = []
    i = 0

    def flush() -> None:
        if plain:
            segments.append(Segment("".join(plain), [], _loc(path, line, column)))
            plain.clear()

    while i < len(raw):
        char = raw[i]
        if char == "\\":
            if i + 1 >= len(raw) or raw[i + 1] not in ALLOWED_ESCAPES:
                raise ParseFailure("P020", "Escape inválido o incompleto.", column + i)
            plain.append(raw[i + 1])
            i += 2
            continue
        if char == "]":
            raise ParseFailure("P027", "Corchete ']' sin apertura correspondiente.", column + i)
        if char != "[":
            plain.append(char)
            i += 1
            continue
        close = i + 1
        escaped = False
        while close < len(raw):
            if raw[close] == "\\":
                escaped = not escaped
                close += 1
                continue
            if raw[close] == "]" and not escaped:
                break
            escaped = False
            close += 1
        if close >= len(raw):
            raise ParseFailure("P021", "Etiqueta '[' sin cierre ']' .", column + i)
        content = raw[i + 1 : close]
        if ":" not in content:
            raise ParseFailure("P022", "Etiqueta incompleta: falta ':' entre marca y texto.", column + i)
        names_text, marked_raw = content.split(":", 1)
        names = names_text.split("+")
        if not names or any(not name for name in names):
            raise ParseFailure("P023", "La lista de marcas no puede estar vacía.", column + i)
        marked = _unescape(marked_raw, column + i + 1 + len(names_text) + 1)
        if not marked:
            raise ParseFailure("P024", "Una etiqueta no puede tener texto vacío.", column + i)
        flush()
        valid_names: list[str] = []
        for name in names:
            definition = mark_definitions.get(name)
            if definition is None:
                raise ParseFailure("P025", f'Marca desconocida: "{name}".', column + i, "Revisa schema/phenomena.yml.")
            if target not in definition.get("targets", []):
                raise ParseFailure("P026", f'La marca "{name}" no puede aplicarse a {target}.', column + i)
            if name not in valid_names:
                valid_names.append(name)
        segments.append(Segment(marked, valid_names, _loc(path, line, column + i)))
        i = close + 1
    flush()
    return segments


def _unescape(value: str, column: int) -> str:
    result: list[str] = []
    i = 0
    while i < len(value):
        if value[i] != "\\":
            result.append(value[i])
            i += 1
            continue
        if i + 1 >= len(value) or value[i + 1] not in ALLOWED_ESCAPES:
            raise ParseFailure("P020", "Escape inválido o incompleto.", column + i)
        result.append(value[i + 1])
        i += 2
    return "".join(result)


def _find_unescaped(raw: str, char: str, start: int = 0) -> int:
    escaped = False
    for index in range(start, len(raw)):
        if raw[index] == "\\":
            escaped = not escaped
            continue
        if raw[index] == char and not escaped:
            return index
        escaped = False
    return -1


def _parse_tokens(
    text: str,
    *,
    path: Path,
    line: int,
    mark_definitions: dict[str, dict[str, Any]],
) -> tuple[list[Token], list[Diagnostic]]:
    tokens: list[Token] = []
    diagnostics: list[Diagnostic] = []
    i = 0
    pending_boundary: Boundary | None = None
    while i < len(text):
        while i < len(text) and text[i].isspace():
            i += 1
        if i >= len(text):
            break
        if text[i] == "~":
            diagnostics.append(Diagnostic("ERROR", "P035", _loc(path, line, i + 1), "El límite '~' necesita un token a la izquierda."))
            i += 1
            while i < len(text) and text[i] == "[":
                close = _find_unescaped(text, "]", i + 1)
                if close < 0:
                    break
                i = close + 1
            continue
        start = i
        prefix_start = i
        while i < len(text) and text[i] in OPENING_PUNCTUATION:
            # An apostrophe inside a contraction is not a prefix because scanning
            # begins at the token's first character, not in its interior.
            i += 1
        punctuation_before = text[prefix_start:i]
        orth_start = i
        brace = -1
        bracket_depth = 0
        escaped = False
        while i < len(text):
            char = text[i]
            if char == "\\":
                escaped = not escaped
                i += 1
                continue
            if char == "[" and not escaped:
                bracket_depth += 1
            elif char == "]" and not escaped and bracket_depth:
                bracket_depth -= 1
            elif char == "{" and not escaped and bracket_depth == 0:
                brace = i
                break
            elif char.isspace() and not escaped and bracket_depth == 0:
                break
            escaped = False
            i += 1
        if brace < 0:
            diagnostics.append(Diagnostic("ERROR", "P030", _loc(path, line, start + 1), "Cada palabra debe incluir una transcripción entre llaves: ORTOGRAFÍA{IPA}."))
            while i < len(text) and not text[i].isspace():
                i += 1
            continue
        ortho_raw = text[orth_start:brace]
        if not ortho_raw:
            diagnostics.append(Diagnostic("ERROR", "P031", _loc(path, line, orth_start + 1), "Falta la palabra escrita antes de '{'."))
        close = _find_unescaped(text, "}", brace + 1)
        if close < 0:
            diagnostics.append(Diagnostic("ERROR", "P032", _loc(path, line, brace + 1), "Llave '{' sin cierre '}'."))
            break
        nested_open = _find_unescaped(text[brace + 1 : close], "{", 0)
        if nested_open >= 0:
            diagnostics.append(Diagnostic("ERROR", "P033", _loc(path, line, brace + nested_open + 2), "No se permiten llaves anidadas en la transcripción."))
        ipa_raw = text[brace + 1 : close]
        if not ipa_raw:
            diagnostics.append(Diagnostic("ERROR", "P034", _loc(path, line, brace + 2), "La transcripción IPA no puede estar vacía."))
        try:
            orth = _parse_marked_text(ortho_raw, path=path, line=line, column=orth_start + 1, target="orthography", mark_definitions=mark_definitions)
            ipa = _parse_marked_text(ipa_raw, path=path, line=line, column=brace + 2, target="ipa", mark_definitions=mark_definitions)
        except ParseFailure as exc:
            diagnostics.append(Diagnostic("ERROR", exc.code, _loc(path, line, exc.column), str(exc), exc.suggestion))
            orth = [Segment(ortho_raw, [], _loc(path, line, orth_start + 1))]
            ipa = [Segment(ipa_raw, [], _loc(path, line, brace + 2))]
        j = close + 1
        suffix_start = j
        while j < len(text) and text[j] in CLOSING_PUNCTUATION:
            j += 1
        punctuation_after = text[suffix_start:j]
        token = Token(
            orthography=orth,
            ipa=ipa,
            punctuation_before=punctuation_before,
            punctuation_after=punctuation_after,
            boundary_after=Boundary(),
            location=_loc(path, line, start + 1),
        )
        if pending_boundary is not None:
            if tokens:
                tokens[-1].boundary_after = pending_boundary
            else:
                diagnostics.append(Diagnostic("ERROR", "P035", _loc(path, line, start + 1), "El límite marcado necesita una palabra a la izquierda."))
            pending_boundary = None
        tokens.append(token)
        i = j
        if i < len(text) and text[i] == "~":
            boundary = Boundary(connected=True, location=_loc(path, line, i + 1))
            i += 1
            while i < len(text) and text[i] == "[":
                close = _find_unescaped(text, "]", i + 1)
                if close < 0:
                    diagnostics.append(Diagnostic("ERROR", "P036", _loc(path, line, i + 1), "Anotación de límite sin cierre ']'."))
                    i = len(text)
                    break
                content = text[i + 1 : close]
                if ":" in content:
                    candidate = content.split(":", 1)[0]
                    candidate_definition = mark_definitions.get(candidate, {})
                    if "orthography" in candidate_definition.get("targets", []):
                        break
                    diagnostics.append(Diagnostic("ERROR", "P037", _loc(path, line, i + 1), "Una anotación de límite usa [fenómeno], sin ':texto'."))
                    i = close + 1
                    continue
                names = content.split("+")
                if not content or any(not name for name in names):
                    diagnostics.append(Diagnostic("ERROR", "P038", _loc(path, line, i + 1), "La anotación de límite no puede estar vacía."))
                for name in names:
                    definition = mark_definitions.get(name)
                    if definition is None:
                        diagnostics.append(Diagnostic("ERROR", "P025", _loc(path, line, i + 1), f'Marca desconocida en límite: "{name}".', "Revisa schema/phenomena.yml."))
                    elif "boundary" not in definition.get("targets", []):
                        diagnostics.append(Diagnostic("ERROR", "P026", _loc(path, line, i + 1), f'La marca "{name}" no puede aplicarse a un límite.'))
                    elif name not in boundary.phenomena:
                        boundary.phenomena.append(name)
                i = close + 1
            pending_boundary = boundary
            if i >= len(text) or text[i].isspace():
                diagnostics.append(Diagnostic("ERROR", "P035", _loc(path, line, i), "El símbolo '~' debe unir dos tokens contiguos."))
                pending_boundary = None
    if pending_boundary is not None:
        diagnostics.append(Diagnostic("ERROR", "P035", _loc(path, line, len(text)), "El límite necesita un token a la derecha."))
    return tokens, diagnostics


def _parse_attributes(source: str, path: Path, line: int) -> tuple[dict[str, str], list[Diagnostic]]:
    diagnostics: list[Diagnostic] = []
    try:
        parts = shlex.split(source, posix=True)
    except ValueError as exc:
        return {}, [Diagnostic("ERROR", "P040", _loc(path, line), f"Atributos inválidos: {exc}")]
    attributes: dict[str, str] = {}
    for item in parts:
        if "=" not in item:
            diagnostics.append(Diagnostic("ERROR", "P041", _loc(path, line), f'Atributo incompleto: "{item}". Se esperaba clave=valor.'))
            continue
        key, value = item.split("=", 1)
        if key in attributes:
            diagnostics.append(Diagnostic("ERROR", "P042", _loc(path, line), f'Atributo repetido: "{key}".'))
        attributes[key] = value
    return attributes, diagnostics


def _metadata_model(raw: dict[str, Any], path: Path) -> tuple[ReadingMetadata, list[Diagnostic]]:
    diagnostics: list[Diagnostic] = []
    level = raw.get("level") if isinstance(raw.get("level"), dict) else {}
    topic = raw.get("topic") if isinstance(raw.get("topic"), dict) else {}
    try:
        model = ReadingMetadata(
            schema_version=raw.get("schemaVersion", 0),
            id=raw.get("id", ""),
            order=raw.get("order", 0),
            kind=raw.get("kind", ""),
            nav_title=raw.get("navTitle", ""),
            title=raw.get("title", ""),
            subtitle=raw.get("subtitle", ""),
            level_min=level.get("min", ""),
            level_max=level.get("max", ""),
            topic={"id": topic.get("id", ""), "label": topic.get("label", "")},
            focus=raw.get("focus", []),
            instructions=raw.get("instructions", ""),
        )
    except (TypeError, AttributeError) as exc:
        diagnostics.append(Diagnostic("ERROR", "P043", _loc(path, 2), f"Metadatos incompatibles: {exc}"))
        model = ReadingMetadata(0, "", 0, "", "", "", "", "", "", {"id": "", "label": ""}, [], "")
    return model, diagnostics


def parse_reading(path: Path, mark_definitions: dict[str, dict[str, Any]]) -> tuple[Reading, list[Diagnostic]]:
    """Parse one ``.phon.md`` source file into a typed reading model."""
    text = unicodedata.normalize("NFC", path.read_text(encoding="utf-8"))
    raw_metadata, body_lines, diagnostics = _read_front_matter(text, path)
    metadata, metadata_diags = _metadata_model(raw_metadata, path)
    diagnostics.extend(metadata_diags)
    blocks: list[Block] = []
    active_block: Block | None = None
    active_phrase: Phrase | None = None
    in_block = False
    body_line_offset = len(text.splitlines()) - len(body_lines)

    for index, raw_line in enumerate(body_lines, 1):
        line_no = body_line_offset + index
        line = raw_line.strip()
        if not line:
            continue
        if line == "::: block" or line.startswith("::: block "):
            if in_block:
                diagnostics.append(Diagnostic("ERROR", "P050", _loc(path, line_no), "No se pueden anidar bloques."))
                continue
            attrs_source = line[len("::: block") :].strip()
            attrs, attr_diags = _parse_attributes(attrs_source, path, line_no)
            diagnostics.extend(attr_diags)
            extra = set(attrs) - {"speaker"}
            if extra:
                diagnostics.append(Diagnostic("ERROR", "P051", _loc(path, line_no), f"Atributos de bloque desconocidos: {', '.join(sorted(extra))}."))
            active_block = Block(speaker=attrs.get("speaker"), location=_loc(path, line_no))
            active_phrase = None
            in_block = True
            continue
        if line == ":::":
            if not in_block or active_block is None:
                diagnostics.append(Diagnostic("ERROR", "P052", _loc(path, line_no), "Cierre de bloque sin apertura."))
                continue
            if not active_block.phrases:
                diagnostics.append(Diagnostic("ERROR", "P053", active_block.location or _loc(path, line_no), "El bloque debe contener al menos una frase."))
            blocks.append(active_block)
            active_block = None
            active_phrase = None
            in_block = False
            continue
        if not in_block or active_block is None:
            diagnostics.append(Diagnostic("ERROR", "P054", _loc(path, line_no), "El contenido fonético debe estar dentro de ::: block ... :::."))
            continue
        if line.startswith("@phrase"):
            attrs, attr_diags = _parse_attributes(line[len("@phrase") :].strip(), path, line_no)
            diagnostics.extend(attr_diags)
            extra = set(attrs) - {"tone", "toneTarget", "pauseBefore"}
            if extra:
                diagnostics.append(Diagnostic("ERROR", "P055", _loc(path, line_no), f"Atributos de frase desconocidos: {', '.join(sorted(extra))}."))
            tone = attrs.get("tone", "none")
            if tone not in TONES:
                diagnostics.append(Diagnostic("ERROR", "P056", _loc(path, line_no), f'Tono desconocido: "{tone}".'))
                tone = "none"
            pause = attrs.get("pauseBefore", "none")
            if pause not in PAUSES:
                diagnostics.append(Diagnostic("ERROR", "P057", _loc(path, line_no), f'Pausa desconocida: "{pause}".'))
                pause = "none"
            target_raw = attrs.get("toneTarget", "last")
            try:
                tone_target: int | str = int(target_raw) if target_raw != "last" else "last"
            except ValueError:
                tone_target = "last"
                diagnostics.append(Diagnostic("ERROR", "P058", _loc(path, line_no), 'toneTarget debe ser "last" o un índice entero basado en 1.'))
            active_phrase = Phrase(tone=tone, tone_target=tone_target, pause_before=pause, location=_loc(path, line_no))
            active_block.phrases.append(active_phrase)
            continue
        if line.startswith("@note"):
            note = line[len("@note") :].strip()
            if not note:
                diagnostics.append(Diagnostic("ERROR", "P059", _loc(path, line_no), "La nota no puede estar vacía."))
            else:
                active_block.notes.append(note)
            continue
        if line.startswith("@"):
            diagnostics.append(Diagnostic("ERROR", "P060", _loc(path, line_no), f"Directiva desconocida: {line.split()[0]} ."))
            continue
        if active_phrase is None:
            diagnostics.append(Diagnostic("ERROR", "P061", _loc(path, line_no), "Debe declararse @phrase antes de los tokens."))
            continue
        tokens, token_diags = _parse_tokens(line, path=path, line=line_no, mark_definitions=mark_definitions)
        active_phrase.tokens.extend(tokens)
        diagnostics.extend(token_diags)

    if in_block and active_block is not None:
        diagnostics.append(Diagnostic("ERROR", "P062", active_block.location or _loc(path, len(text.splitlines())), "Bloque sin cierre :::."))
    return Reading(metadata=metadata, blocks=blocks, source=path, metadata_raw=raw_metadata), diagnostics
