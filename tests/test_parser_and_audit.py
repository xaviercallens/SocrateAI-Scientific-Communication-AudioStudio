"""Unit tests for script parsing, short chunking, and pre-TTS audit gates."""
from __future__ import annotations

from pathlib import Path

from mixsciencehistoirelean.parser import (
    audit_script_file,
    audit_script_text,
    clean_text_for_tts,
    normalize_rhythm_key,
    parse_script,
    split_paragraph_short,
)


def test_clean_text_strips_emphasis_and_code() -> None:
    assert clean_text_for_tts("Une *belle* **preuve** en `Lean 4`.") == "Une belle preuve en Lean 4."


def test_normalize_rhythm_key_matches_keywords() -> None:
    assert normalize_rhythm_key("très intime et chaleureux") == "intime et complice"
    assert normalize_rhythm_key("inconnu") == "lointain et recueilli"


def test_split_paragraph_short_respects_word_cap() -> None:
    long_para = " ".join(["Un mot clair et simple." for _ in range(45)])
    chunks = split_paragraph_short(long_para, max_words=30)
    assert len(chunks) > 1
    assert all(len(c.split()) <= 30 for c in chunks)


def test_parse_script_inserts_phi_chime_before_carnet() -> None:
    sample = (
        "TITRE : Test\n"
        "[RYTHME : lointain et recueilli]\n"
        "NARRATEUR :\n"
        "Une nuit calme sous les étoiles.\n"
        "VOIX DU CARNET :\n"
        "Voici la démonstration concise.\n"
    )
    events = parse_script(sample)
    kinds = [e.kind for e in events]
    assert kinds == ["SPEECH", "CHIME", "SPEECH"]
    assert events[2].bed_mode == "carnet"


def test_audit_rejects_short_pause_and_forbidden_term() -> None:
    bad = (
        "NARRATEUR :\n"
        "Bonjour <short pause> monde avec SecretName.\n"
    )
    report = audit_script_text(bad, forbidden_terms=("SecretName",))
    assert not report.passed
    assert any("short" in e.lower() for e in report.errors)
    assert any("SecretName" in e for e in report.errors)


def test_audit_rejects_duplicate_chunks() -> None:
    dup = "Voici une phrase suffisamment longue pour déclencher la détection de doublons."
    text = f"NARRATEUR :\n{dup}\n\n{dup}\n"
    report = audit_script_text(text)
    assert not report.passed
    assert any("Duplicate" in e for e in report.errors)


def test_sample_ep00_passes_audit() -> None:
    sample_path = Path(__file__).resolve().parent.parent / "examples" / "sample_ep00.txt"
    report = audit_script_file(sample_path, min_words=50)
    assert report.passed, report.errors
    assert report.speakers_seen == ["GRAND CONTEUR", "NARRATEUR", "VOIX DU CARNET"]
