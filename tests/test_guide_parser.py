from pathlib import Path

from tools.guide_parser import render_guide_markdown


def test_guide_fragment_is_sanitized() -> None:
    html = str(
        render_guide_markdown(
            Path("guide.md"),
            '# Title\n\n<span class="sp-flap" onclick="evil()">[ɾ]</span>\n\n<script>alert(1)</script>\n',
            {"sp-flap"},
        )
    )
    assert "<h1>Title</h1>" in html
    assert '<span class="sp-flap">[ɾ]</span>' in html
    assert "onclick" not in html
    assert "<script" not in html
