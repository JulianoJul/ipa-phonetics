"""Typed source and intermediate representation models."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class SourceLocation:
    path: Path
    line: int
    column: int = 1


@dataclass(frozen=True)
class Diagnostic:
    severity: str
    code: str
    location: SourceLocation
    message: str
    suggestion: str | None = None


@dataclass
class Segment:
    value: str
    marks: list[str] = field(default_factory=list)
    location: SourceLocation | None = None


@dataclass
class Boundary:
    connected: bool = False
    phenomena: list[str] = field(default_factory=list)
    location: SourceLocation | None = None


@dataclass
class Token:
    orthography: list[Segment]
    ipa: list[Segment]
    punctuation_before: str = ""
    punctuation_after: str = ""
    boundary_after: Boundary = field(default_factory=Boundary)
    location: SourceLocation | None = None


@dataclass
class Phrase:
    tone: str = "none"
    tone_target: int | str = "last"
    pause_before: str = "none"
    tokens: list[Token] = field(default_factory=list)
    location: SourceLocation | None = None


@dataclass
class Block:
    speaker: str | None = None
    notes: list[str] = field(default_factory=list)
    phrases: list[Phrase] = field(default_factory=list)
    location: SourceLocation | None = None


@dataclass
class ReadingMetadata:
    schema_version: int
    id: str
    order: int
    kind: str
    nav_title: str
    title: str
    subtitle: str
    level_min: str
    level_max: str
    topic: dict[str, str]
    focus: list[str]
    instructions: str


@dataclass
class Reading:
    metadata: ReadingMetadata
    blocks: list[Block]
    source: Path
    metadata_raw: dict = field(default_factory=dict)
