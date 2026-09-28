from pathlib import Path

from tools.export_ai_review import _fenced, collect_files, create_report


def test_compact_report_omits_tests_legacy_and_build_outputs() -> None:
    paths = {path.relative_to(Path(__file__).resolve().parents[1]).as_posix() for path in collect_files("compact")}
    assert "README.md" in paths
    assert "content/readings/daily-life.phon.md" in paths
    assert "audit/approved_changes.yml" in paths
    assert "audit/current_coverage.yml" in paths
    assert not any(path.startswith("tests/") for path in paths)
    assert not any(path.startswith("legacy/") for path in paths)
    assert not any(path.startswith("dist/") for path in paths)


def test_full_report_includes_tests_and_available_legacy() -> None:
    paths = {path.relative_to(Path(__file__).resolve().parents[1]).as_posix() for path in collect_files("full")}
    assert "tests/test_build.py" in paths
    assert ("legacy/guia_completa_ingles_v3.md" in paths) == (Path(__file__).resolve().parents[1] / "legacy/guia_completa_ingles_v3.md").exists()
    assert ("legacy/practica_lectura_fonetica_v4_auditada.html" in paths) == (Path(__file__).resolve().parents[1] / "legacy/practica_lectura_fonetica_v4_auditada.html").exists()
    assert "audit/approved_changes.yml" in paths


def test_report_has_ai_prompt_and_safe_nested_fences() -> None:
    report = create_report("compact")
    assert "Solicitud sugerida" in report
    assert "tests/" in report  # Indica claramente que se excluyeron del perfil resumido.
    fenced = _fenced("```python\nprint('ok')\n```", "text")
    assert fenced.startswith("````text\n")
    assert fenced.endswith("\n````")
