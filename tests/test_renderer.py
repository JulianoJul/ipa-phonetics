from __future__ import annotations

from pathlib import Path

from tools.models import Block, Phrase, Segment, Token
from tools.renderer import _full_block_html, render_block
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


def test_legend_yod_uses_css_strike_instead_of_unicode_combining_overlay() -> None:
    assert PHENOMENA["marks"]["yod-drop"]["legend"]["text"] == "j"
    assert "̶" not in PHENOMENA["marks"]["yod-drop"]["legend"]["text"]
    assert "̶" not in PHENOMENA["marks"]["elision"]["legend"]["text"]


def test_new_boundary_markers_show_the_selected_sound() -> None:
    for ipa, mark, marker in (("ʃij", "intrusion", "j"), ("doʊw", "intrusion", "w"), ("sliːpː", "gemination", "pː")):
        left = Token(orthography=[Segment("left")], ipa=[Segment(ipa)])
        left.boundary_after.connected = True
        left.boundary_after.phenomena.append(mark)
        right = Token(orthography=[Segment("right")], ipa=[Segment("ə")])
        html = str(render_block(Block(phrases=[Phrase(tokens=[left, right])]), PHENOMENA))
        assert f'data-mark="{mark}"' in html
        assert f">{marker}</span>" in html


def test_renderer_provides_full_text_and_ipa_without_changing_transcription() -> None:
    left = Token(orthography=[Segment("See", ["stress"])], ipa=[Segment("siː", ["stress"])])
    left.boundary_after.connected = True
    right = Token(orthography=[Segment("it")], ipa=[Segment("ɪt")])
    block = Block(phrases=[Phrase(tone="fall", tokens=[left, right])])
    orth = str(_full_block_html(block, "orthography", PHENOMENA))
    ipa = str(_full_block_html(block, "ipa", PHENOMENA))
    interlinear = str(render_block(block, PHENOMENA))

    assert 'data-preview-effects="stress linking"' in orth
    assert 'data-preview-effects="stress linking"' in ipa
    assert 'data-preview-effects="stress linking"' in interlinear
    assert 'data-preview-effects="tone-fall"' in ipa
    assert 'data-boundary="linking"' not in orth
    assert 'data-boundary="linking"' in ipa
    assert 'class="sp-stress"' in orth and 'class="sp-stress"' in ipa
    assert 'data-preview-word="See" data-preview-ipa="siː"' in orth


def test_preview_attributes_escape_word_and_ipa() -> None:
    token = Token(orthography=[Segment('a"<&')], ipa=[Segment('ʔ"<&')])
    html = str(render_block(Block(phrases=[Phrase(tokens=[token])]), PHENOMENA))
    assert 'data-preview-word="a&quot;&lt;&amp;"' in html
    assert 'data-preview-ipa="ʔ&quot;&lt;&amp;"' in html
