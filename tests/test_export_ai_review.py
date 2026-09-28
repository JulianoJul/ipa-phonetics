from pathlib import Path

from tools.export_ai_review import _fenced, collect_files, create_report
from tools.validator import load_phenomena


def test_compact_report_omits_tests_legacy_and_build_outputs() -> None:
    paths = {path.relative_to(Path(__file__).resolve().parents[1]).as_posix() for path in collect_files("compact")}
    assert "README.md" in paths
    assert "CHANGELOG.md" in paths
    assert "MIGRATION_NOTES.md" not in paths
    assert "arquitectura_sistema_practica_fonetica.md" not in paths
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


def test_content_report_contains_only_readings_guide_and_legend_guide() -> None:
    root = Path(__file__).resolve().parents[1]
    paths = {path.relative_to(root).as_posix() for path in collect_files("content")}
    expected = {"content/legend_guide.md"}
    expected.update(path.relative_to(root).as_posix() for path in (root / "content/guide").glob("*.md"))
    expected.update(path.relative_to(root).as_posix() for path in (root / "content/readings").glob("*.phon.md"))
    assert paths == expected

    report = create_report("content")
    assert "Audita únicamente el contenido incluido" in report
    assert "content/legend_guide.md" in report
    assert "Commit incluido" not in report
    assert "Estado Git" not in report
    assert "tools/" not in report
    assert "tests/" not in report


def test_code_report_includes_implementation_tests_and_schema_only() -> None:
    root = Path(__file__).resolve().parents[1]
    paths = {path.relative_to(root).as_posix() for path in collect_files("code")}
    assert "Makefile" in paths
    assert "pyproject.toml" in paths
    assert "tools/build.py" in paths
    assert "src/templates/app.html.j2" in paths
    assert "tests/test_build.py" in paths
    assert "schema/phenomena.yml" in paths
    assert not any(path.startswith(("content/", "audit/", "legacy/")) for path in paths)

    report = create_report("code")
    assert "Audita únicamente la implementación" in report
    assert "contenido editorial está excluido" in report
    header = report.partition("## Índice de archivos\n")[0]
    assert "Commit incluido" not in header
    index = report.partition("## Índice de archivos\n")[2].partition("\n## Archivos del proyecto")[0]
    assert "content/" not in index
    assert "audit/" not in index


def test_legend_guide_documents_every_registered_legend() -> None:
    root = Path(__file__).resolve().parents[1]
    phenomena = load_phenomena(root / "schema/phenomena.yml")
    guide = (root / "content/legend_guide.md").read_text(encoding="utf-8")
    keys = set(phenomena["marks"]) | set(phenomena["boundaries"])
    assert all(f"`{key}`" in guide for key in keys)
    assert all(f"`{tone}`" in guide for tone in phenomena["tones"])


def test_report_has_ai_prompt_and_safe_nested_fences() -> None:
    report = create_report("compact")
    assert "Solicitud sugerida" in report
    assert "tests/" in report  # Indica claramente que se excluyeron del perfil resumido.
    fenced = _fenced("```python\nprint('ok')\n```", "text")
    assert fenced.startswith("````text\n")
    assert fenced.endswith("\n````")
