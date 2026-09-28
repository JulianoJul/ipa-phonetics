from __future__ import annotations

from pathlib import Path

from tools.models import Block, Phrase, Segment, Token
from tools.renderer import render_block
from tools.validator import load_phenomena


PHENOMENA = load_phenomena(Path(__file__).resolve().parents[1] / "schema" / "phenomena.yml")


def test_renderer_escapes_content_and_emits_real_markers() -> None:
    token = Token(
        orthography=[Segment("<button>", [])],
        ipa=[Segment("bʌ", []), Segment("ʔ", ["glottal-replacement"]), Segment("n̩", ["yod-drop"])],
    )
    html = str(render_block(Block(phrases=[Phrase(tone="fall", tokens=[token])]), PHENOMENA))
    assert "&lt;button&gt;" in html
    assert "<button>" not in html
    assert 'data-mark="glottal-replacement"' in html
    assert "ʔ" in html
    assert "mark-indicator" not in html and "ʲ" not in html


def test_boundary_markers_render_outside_word_ipa() -> None:
    left = Token(orthography=[Segment("walked")], ipa=[Segment("wɔːkt")])
    left.boundary_after.connected = True
    left.boundary_after.phenomena.append("combination")
    right = Token(orthography=[Segment("down")], ipa=[Segment("daʊn")])
    html = str(render_block(Block(phrases=[Phrase(tokens=[left, right])]), PHENOMENA))
    assert 'data-boundary="linking"' in html
    assert 'data-mark="combination"' in html
    assert "C⌣C" in html


def test_multiple_marks_keep_semantic_classes() -> None:
    token = Token(
        orthography=[Segment("learn", ["stress"])],
        ipa=[Segment("lɜːrn", ["rhotic", "stress"])],
    )
    html = str(render_block(Block(phrases=[Phrase(tokens=[token])]), PHENOMENA))
    assert 'data-mark="rhotic"' in html
    assert 'data-mark="stress"' in html
    assert "sp-rhotic" in html and "sp-stress" in html
