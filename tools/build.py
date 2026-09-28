"""CLI build: parse, validate, render, and write autonomous HTML files."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import os
import re
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

from tools.diagnostics import format_diagnostic, has_errors
from tools.models import Diagnostic, SourceLocation
from tools.phon_parser import parse_reading
from tools.renderer import render_app
from tools.validator import load_phenomena, validate_phenomena, validate_readings


ROOT = Path(__file__).resolve().parents[1]


class GeneratedHTMLInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.controls: list[str] = []
        self.external_assets: list[str] = []
        self.inline_handlers: list[str] = []
        self.groups: dict[str, list[tuple[str, str]]] = {}
        self.tabs: dict[str, list[tuple[str, str, bool, str]]] = {}
        self.panels: dict[str, tuple[str, bool]] = {}
        self.group_stack: list[str] = []
        self.languages: list[str] = []
        self.document_tags: Counter[str] = Counter()
        self.routes: list[str] = []
        self.charset = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag in {"html", "head", "body"}:
            self.document_tags[tag] += 1
        if values.get("id"):
            self.ids.append(values["id"] or "")
        if values.get("aria-controls"):
            self.controls.append(values["aria-controls"] or "")
        for key, value in attrs:
            if key.lower().startswith("on"):
                self.inline_handlers.append(key)
        if tag in {"script", "img", "link", "iframe", "audio", "video", "source"}:
            url = values.get("src") or values.get("href") or ""
            if url.startswith(("http://", "https://", "//")):
                self.external_assets.append(url)
        if tag == "html":
            self.languages.append(values.get("lang", "") or "")
        if tag == "meta" and values.get("charset", "").lower() == "utf-8":
            self.charset = True
        if values.get("data-tab-group"):
            self.group_stack.append(values["data-tab-group"] or "")
            self.groups.setdefault(values["data-tab-group"] or "", [])
        if values.get("role") == "tab":
            group = self.group_stack[-1] if self.group_stack else ""
            if group:
                self.tabs.setdefault(group, []).append((
                    values.get("id", "") or "",
                    values.get("aria-controls", "") or "",
                    values.get("aria-selected") == "true",
                    values.get("tabindex", "") or "",
                ))
        if values.get("data-tab-route"):
            self.routes.append(values["data-tab-route"] or "")
        if "data-tab-panel" in values:
            self.panels[values.get("id", "") or ""] = (values.get("aria-labelledby", "") or "", "hidden" not in values)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag == "nav" and self.group_stack:
            self.group_stack.pop()


def _html_diagnostics(name: str, html: str) -> list[Diagnostic]:
    path = Path("dist") / name
    result: list[Diagnostic] = []
    if not html.lstrip().lower().startswith("<!doctype html>"):
        result.append(Diagnostic("ERROR", "B001", SourceLocation(path, 1), "Falta <!doctype html>."))
    if html.lower().count("<!doctype") != 1:
        result.append(Diagnostic("ERROR", "B014", SourceLocation(path, 1), "El archivo debe contener exactamente un doctype HTML."))
    if not re.search(r'<html\b[^>]*\blang="es"', html, re.I):
        result.append(Diagnostic("ERROR", "B002", SourceLocation(path, 1), 'El documento debe declarar lang="es".'))
    if not re.search(r'<meta\s+charset="UTF-8"', html, re.I):
        result.append(Diagnostic("ERROR", "B003", SourceLocation(path, 1), "Falta la declaración UTF-8."))
    inspector = GeneratedHTMLInspector()
    inspector.feed(html)
    inspector.close()
    if any(inspector.document_tags.get(tag) != 1 for tag in ("html", "head", "body")):
        result.append(Diagnostic("ERROR", "B015", SourceLocation(path, 1), "Debe existir exactamente una etiqueta html, head y body."))
    duplicates = sorted({item for item in inspector.ids if inspector.ids.count(item) > 1})
    for item in duplicates:
        result.append(Diagnostic("ERROR", "B004", SourceLocation(path, 1), f'ID HTML duplicado: "{item}".'))
    ids = set(inspector.ids)
    for target in inspector.controls:
        if target not in ids:
            result.append(Diagnostic("ERROR", "B005", SourceLocation(path, 1), f'aria-controls apunta al ID inexistente "{target}".'))
    for group, tabs in inspector.tabs.items():
        selected = [item for item in tabs if item[2]]
        if len(selected) != 1:
            result.append(Diagnostic("ERROR", "B011", SourceLocation(path, 1), f'El grupo de pestañas "{group}" debe tener exactamente una pestaña seleccionada.'))
            continue
        for tab_id, panel_id, is_selected, tabindex in tabs:
            panel = inspector.panels.get(panel_id)
            if panel is None:
                result.append(Diagnostic("ERROR", "B012", SourceLocation(path, 1), f'La pestaña del grupo "{group}" apunta a un panel inexistente "{panel_id}".'))
                continue
            if panel[0] != tab_id:
                result.append(Diagnostic("ERROR", "B013", SourceLocation(path, 1), f'aria-labelledby incorrecto para el panel "{panel_id}".'))
            if panel[1] is not is_selected:
                result.append(Diagnostic("ERROR", "B016", SourceLocation(path, 1), f'El estado hidden del panel "{panel_id}" no corresponde a su pestaña.'))
            if tabindex != ("0" if is_selected else "-1"):
                result.append(Diagnostic("ERROR", "B017", SourceLocation(path, 1), f'tabindex incorrecto para la pestaña "{tab_id}".'))
    if len(inspector.routes) != len(set(inspector.routes)):
        result.append(Diagnostic("ERROR", "B018", SourceLocation(path, 1), "Los destinos de hash de las pestañas deben ser únicos."))
    if inspector.inline_handlers:
        result.append(Diagnostic("ERROR", "B006", SourceLocation(path, 1), f"Se encontraron manejadores inline: {', '.join(sorted(set(inspector.inline_handlers)))}."))
    if inspector.external_assets or re.search(r"url\(\s*['\"]?https?://", html, re.I):
        result.append(Diagnostic("ERROR", "B007", SourceLocation(path, 1), "El HTML depende de un recurso externo y no es autónomo."))
    if "window.PHONETIC_TEXTS" in html or "textos.compilados.js" in html:
        result.append(Diagnostic("ERROR", "B008", SourceLocation(path, 1), "El documento contiene una dependencia de la arquitectura anterior."))
    if "AUTO-GENERATED" not in html:
        result.append(Diagnostic("ERROR", "B009", SourceLocation(path, 1), "Falta el aviso de documento generado automáticamente."))
    for required in ("meta charset", "data-theme-toggle", "data-tab-group"):
        if required not in html:
            result.append(Diagnostic("ERROR", "B010", SourceLocation(path, 1), f"No se encontró el elemento requerido: {required}."))
    return result


def _load_sources(verbose: bool = False):
    diagnostics: list[Diagnostic] = []
    phenomena_path = ROOT / "schema" / "phenomena.yml"
    schema_path = ROOT / "schema" / "reading.schema.json"
    try:
        phenomena = load_phenomena(phenomena_path)
    except Exception as exc:
        return {}, [], [Diagnostic("ERROR", "B020", SourceLocation(phenomena_path, 1), f"No se pudo cargar el registro de fenómenos: {exc}")]
    diagnostics.extend(validate_phenomena(phenomena, phenomena_path))
    definitions = phenomena.get("marks", {})
    readings = []
    paths = sorted((ROOT / "content" / "readings").glob("*.phon.md"))
    if not paths:
        diagnostics.append(Diagnostic("ERROR", "B021", SourceLocation(ROOT / "content" / "readings", 1), "No se encontraron lecturas .phon.md."))
    for path in paths:
        if verbose:
            print(f"Analizando {path.relative_to(ROOT)}")
        try:
            reading, items = parse_reading(path, definitions)
            readings.append(reading)
            diagnostics.extend(items)
        except Exception as exc:
            diagnostics.append(Diagnostic("ERROR", "B022", SourceLocation(path, 1), f"Fallo al analizar la lectura: {exc}"))
    diagnostics.extend(validate_readings(readings, phenomena, schema_path))
    guide_files = sorted((ROOT / "content" / "guide").glob("*.md"))
    if not guide_files:
        diagnostics.append(Diagnostic("ERROR", "B023", SourceLocation(ROOT / "content" / "guide", 1), "No se encontraron secciones Markdown de la guía."))
    return phenomena, readings, diagnostics


def _write_outputs(outputs: dict[Path, str]) -> None:
    temporary: list[tuple[Path, Path]] = []
    try:
        for destination, text in outputs.items():
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=destination.parent, prefix=f".{destination.name}.", suffix=".tmp", delete=False) as handle:
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
                temporary.append((Path(handle.name), destination))
                os.chmod(handle.name, 0o644)
        for temp_path, destination in temporary:
            os.replace(temp_path, destination)
    finally:
        for temp_path, _ in temporary:
            if temp_path.exists():
                temp_path.unlink()


def build(*, check: bool = False, strict: bool = False, verbose: bool = False) -> int:
    phenomena, readings, diagnostics = _load_sources(verbose)
    if has_errors(diagnostics, strict=strict):
        for item in diagnostics:
            print(format_diagnostic(item, strict=strict), file=sys.stderr)
        return 1

    try:
        app = render_app(ROOT, readings, phenomena)
    except Exception as exc:
        print(f"ERROR B030 {exc}", file=sys.stderr)
        return 1
    diagnostics.extend(_html_diagnostics("ipa.html", app))
    if has_errors(diagnostics, strict=strict):
        for item in diagnostics:
            print(format_diagnostic(item, strict=strict), file=sys.stderr)
        return 1

    outputs = {ROOT / "dist" / "ipa.html": app}
    if check:
        stale = [path.relative_to(ROOT) for path, content in outputs.items() if not path.exists() or path.read_text(encoding="utf-8") != content]
        stale.extend(
            path.relative_to(ROOT)
            for path in (ROOT / "dist" / "guia.html", ROOT / "dist" / "practica.html")
            if path.exists()
        )
        if stale:
            for path in stale:
                code = "B041" if path.name in {"guia.html", "practica.html"} else "B040"
                message = "salida separada obsoleta; solo se distribuye dist/ipa.html" if code == "B041" else "el archivo generado no está actualizado"
                print(f"ERROR {code} {path}: {message}.", file=sys.stderr)
            return 1
    else:
        _write_outputs(outputs)
        for old_output in (ROOT / "dist" / "guia.html", ROOT / "dist" / "practica.html"):
            old_output.unlink(missing_ok=True)

    print(f"✓ {len(readings)} lecturas válidas")
    print(f"✓ {len(sorted((ROOT / 'content' / 'guide').glob('*.md')))} secciones de guía válidas")
    for path in outputs:
        print(f"✓ {path.relative_to(ROOT)}")
    warning_count = sum(item.severity == "WARNING" for item in diagnostics)
    print(f"\nBuild completado: 0 errores, {warning_count} advertencias.")
    if verbose:
        for path, content in outputs.items():
            print(f"{path.relative_to(ROOT)} sha256={hashlib.sha256(content.encode('utf-8')).hexdigest()}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida y genera la guía y práctica unificadas en un HTML autónomo.")
    parser.add_argument("--check", action="store_true", help="Comprueba que dist/ esté actualizado sin modificar archivos.")
    parser.add_argument("--strict", action="store_true", help="Convierte advertencias en errores.")
    parser.add_argument("--verbose", action="store_true", help="Muestra archivos y hashes generados.")
    args = parser.parse_args()
    return build(check=args.check, strict=args.strict, verbose=args.verbose)


if __name__ == "__main__":
    raise SystemExit(main())
