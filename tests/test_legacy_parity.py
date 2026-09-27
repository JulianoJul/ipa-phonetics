"""Checks that migration preserved the audited practice word by word."""

from pathlib import Path

from tools.migrate_legacy import CLASS_TO_TONE, TreeParser, _marked_leaves, _strip_trailing_punctuation
from tools.phon_parser import parse_reading
from tools.validator import load_phenomena


ROOT = Path(__file__).resolve().parents[1]
LEGACY_HTML = ROOT / "legacy" / "practica_lectura_fonetica_v4_auditada.html"
if not LEGACY_HTML.exists():
    LEGACY_HTML = ROOT / "practica_lectura_fonetica_v4_auditada.html"


def test_migrated_readings_match_legacy_words_ipa_marks_and_boundaries() -> None:
    parser = TreeParser()
    parser.feed(LEGACY_HTML.read_text(encoding="utf-8"))
    sections = {item.attrs.get("id", "").removeprefix("tab-"): item for item in parser.root.find_all("section", "tab-panel")}
    mapping = {
        "daily": "daily-life",
        "science": "science",
        "travel": "travel",
        "story": "story",
        "dialogue": "dialogue",
    }
    mark_data = load_phenomena(ROOT / "schema" / "phenomena.yml")["marks"]
    compared = 0

    for old_id, new_id in mapping.items():
        old_blocks = sections[old_id].find_all("div", "rp")
        reading, diagnostics = parse_reading(ROOT / "content" / "readings" / f"{new_id}.phon.md", mark_data)
        assert diagnostics == []
        assert len(old_blocks) == len(reading.blocks)
        for old_block, new_block in zip(old_blocks, reading.blocks, strict=True):
            old_words = []
            for child in old_block.children:
                if getattr(child, "tag", None) != "span" or "wt" not in child.classes():
                    continue
                orth = next(item for item in child.find_all("span") if "el" in item.classes())
                ipa = next(item for item in child.find_all("span") if "fl" in item.classes())
                orth_text = orth.text()
                orth_leaves, _ = _strip_trailing_punctuation(_marked_leaves(orth)[0])
                ipa_leaves, tone_classes, link = _marked_leaves(ipa)
                ipa_leaves, punctuation = _strip_trailing_punctuation(ipa_leaves)
                old_words.append((
                    orth_text,
                    "".join(value for value, _ in ipa_leaves),
                    orth_leaves,
                    ipa_leaves,
                    punctuation,
                    tone_classes,
                    link,
                ))
            new_words = [(phrase, token) for phrase in new_block.phrases for token in phrase.tokens]
            assert len(old_words) == len(new_words), f"cantidad de palabras: {new_id}"
            for old, (phrase, token) in zip(old_words, new_words, strict=True):
                old_orth, old_ipa, old_orth_leaves, old_ipa_leaves, punctuation, tone_classes, old_link = old
                new_orth = token.punctuation_before + "".join(item.value for item in token.orthography) + token.punctuation_after
                new_ipa = "".join(item.value for item in token.ipa)
                assert old_orth == new_orth
                assert old_ipa == new_ipa
                assert punctuation == token.punctuation_after
                assert old_link == (token.boundary_after == "link")
                assert [(item.value, tuple(item.marks)) for item in token.orthography] == old_orth_leaves
                assert [(item.value, tuple(item.marks)) for item in token.ipa] == old_ipa_leaves
                expected_tones = {CLASS_TO_TONE[name] for name in tone_classes if name in CLASS_TO_TONE}
                if expected_tones:
                    assert phrase.tone in expected_tones
                compared += 1

    assert compared == 331
