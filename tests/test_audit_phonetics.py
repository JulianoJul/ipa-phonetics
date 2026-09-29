from __future__ import annotations

from pathlib import Path

import yaml

from tools.audit_phonetics import audit_readings, coverage_violations, format_audit
from tools.phon_parser import parse_reading
from tools.validator import load_phenomena


ROOT = Path(__file__).resolve().parents[1]


def project_readings():
    phenomena = load_phenomena(ROOT / "schema" / "phenomena.yml")
    readings = []
    for path in sorted((ROOT / "content" / "readings").glob("*.phon.md")):
        reading, diagnostics = parse_reading(path, phenomena["marks"])
        assert diagnostics == []
        readings.append(reading)
    return phenomena, readings


def test_audit_reports_confirmed_process_totals_and_scopes() -> None:
    phenomena, readings = project_readings()
    reports = audit_readings(readings, phenomena)
    totals = {
        key: sum(sum(report["phenomena"].get(key, {}).values()) for report in reports.values())
        for key in ("flap", "glottalization", "assimilation", "elision", "yod-drop", "combination", "cluster", "linking")
    }
    assert totals == {
        "flap": 10,
        "glottalization": 2,
        "assimilation": 4,
        "elision": 6,
        "yod-drop": 4,
        "combination": 4,
        "cluster": 2,
        "linking": 82,
    }
    assert reports["daily-life"]["marks"]["elision"]["orthography"] == 3
    assert reports["daily-life"]["marks"]["assimilation"]["boundary"] == 1
    assert reports["daily-life"]["marks"]["intrusion"]["boundary"] == 2
    assert reports["science"]["marks"]["intrusion"]["boundary"] == 1
    assert reports["science"]["marks"]["gemination"]["boundary"] == 1
    assert reports["travel"]["marks"]["unreleased-stop"]["ipa"] == 1
    assert reports["travel"]["marks"]["cluster"]["ipa"] == 1
    assert "Sufijo -ed" in format_audit(readings, phenomena)
    assert coverage_violations(readings, phenomena) == []


def test_approved_change_manifest_matches_current_block_ipa() -> None:
    phenomena, readings = project_readings()
    manifest = yaml.safe_load((ROOT / "audit" / "approved_changes.yml").read_text(encoding="utf-8"))
    assert manifest["schemaVersion"] == 1
    changes = manifest["changes"]
    assert changes and all(change["status"] in {"proposed", "approved", "rejected"} for change in changes)
    required = {"reading", "block", "text", "before", "after", "phenomenon", "category", "rationale", "status"}
    assert all(required <= set(change) for change in changes)
    assert any(change["status"] == "proposed" for change in changes)
    by_id = {reading.metadata.id: reading for reading in readings}
    for change in changes:
        if change["status"] != "approved":
            continue
        block = by_id[change["reading"]].blocks[change["block"] - 1]
        ipa = " ".join(
            "".join(segment.value for segment in token.ipa)
            for phrase in block.phrases
            for token in phrase.tokens
        )
        assert change["after"].strip("/") in ipa, change["text"]
