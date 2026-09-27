from __future__ import annotations

from pathlib import Path

from tools.models import Block, Phrase, Segment, Token
from tools.renderer import render_block
from tools.validator import load_phenomena


PHENOMENA = load_phenomena(Path(__file__).resolve().parents[1] / "schema" / "phenomena.yml")


def test_renderer_escapes_content_and_emits_real_markers() -> None:
    token = Token(
        orthography=[Segment("<button>", [])],
        ipa=[Segment("bʌt", ["glottal"]), Segment("n̩", ["yod-drop"])],
    )
    html = str(render_block(Block(phrases=[Phrase(tone="fall", tokens=[token])]), PHENOMENA))
    assert "&lt;button&gt;" in html
    assert "<button>" not in html
    assert "mark-indicator" in html
    assert "ʔ" in html and "ʲ" in html


def test_multiple_marks_keep_semantic_classes() -> None:
    token = Token(
        orthography=[Segment("learn", ["stress"])],
        ipa=[Segment("lɜːrn", ["rhotic", "stress"])],
    )
    html = str(render_block(Block(phrases=[Phrase(tokens=[token])]), PHENOMENA))
    assert 'data-mark="rhotic"' in html
    assert 'data-mark="stress"' in html
    assert "sp-rhotic" in html and "sp-stress" in html
