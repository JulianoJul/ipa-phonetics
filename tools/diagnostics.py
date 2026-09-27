"""Formatting and collection helpers for compiler diagnostics."""

from __future__ import annotations

from collections.abc import Iterable

from tools.models import Diagnostic


def format_diagnostic(item: Diagnostic, *, strict: bool = False) -> str:
    severity = "ERROR" if strict and item.severity == "WARNING" else item.severity
    loc = item.location
    text = f"{severity} {item.code} {loc.path}:{loc.line}:{loc.column}\n{item.message}"
    if item.suggestion:
        text += f"\nSugerencia: {item.suggestion}"
    return text


def has_errors(items: Iterable[Diagnostic], *, strict: bool = False) -> bool:
    return any(item.severity == "ERROR" or (strict and item.severity == "WARNING") for item in items)
