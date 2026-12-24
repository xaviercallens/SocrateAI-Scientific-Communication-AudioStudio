"""Unit tests for TTS chunk QA guarding, cost estimation, and Lean 4 log auditing."""
from __future__ import annotations

from pathlib import Path

from mixsciencehistoirelean.lean_bridge import sha256_file, slice_lean_annexes, verify_lean_log
from mixsciencehistoirelean.tts_guard import (
    chunk_cache_key,
    estimate_tts_cost_usd,
    evaluate_chunk_qa,
    split_chunk_midpoint,
)


def test_evaluate_chunk_qa_detects_truncation_loop_and_duration_cap() -> None:
    ok = evaluate_chunk_qa("NARRATEUR", "Une belle étoile brille ce soir sur la mer.", duration_s=3.0)
    assert ok.accepted

    trunc = evaluate_chunk_qa("NARRATEUR", "Un deux trois quatre cinq six sept huit neuf dix.", duration_s=0.5)
    assert not trunc.accepted and "truncated" in trunc.reason

    loop = evaluate_chunk_qa("NARRATEUR", "Bonjour tout le monde.", duration_s=6.0)
    assert not loop.accepted and "repeated" in loop.reason

    too_long = evaluate_chunk_qa("NARRATEUR", "word " * 120, duration_s=50.0)
    assert not too_long.accepted and "duration_exceeds" in too_long.reason


def test_split_chunk_midpoint_preserves_words() -> None:
    text = "Première idée très simple, deuxième idée limpide, troisième remarque utile, conclusion claire."
    left, right = split_chunk_midpoint(text)
    assert left and right
    assert (left + " " + right) == text


def test_chunk_cache_key_deterministic_and_cost_formula() -> None:
    k1 = chunk_cache_key("v1", "gemini-3.8-flash-tts", "calm", "Bonjour")
    k2 = chunk_cache_key("v1", "gemini-3.8-flash-tts", "calm", "Bonjour")
    k3 = chunk_cache_key("v2", "gemini-3.8-flash-tts", "calm", "Bonjour")
    assert k1 == k2 and k1 != k3 and len(k1) == 24
    cost = estimate_tts_cost_usd(input_text_tokens=10_000, output_audio_tokens=50_000)
    assert cost == 0.455


def test_slice_minimal_lean_annexes_and_verify_log() -> None:
    lean_path = Path(__file__).resolve().parent.parent / "examples" / "MinimalProof.lean"
    source = lean_path.read_text(encoding="utf-8")
    annexes = slice_lean_annexes(source, namespace_name="MixScienceHistoireLean.Example")
    assert sorted(annexes) == [1, 2]
    assert "dual_scale_sq_ge_two_prod" in annexes[1]
    assert "lean_without_comprehension_rejected" in annexes[2]
    assert len(sha256_file(lean_path)) == 64

    good_log = "'foo' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
    ok, issues = verify_lean_log(good_log, exit_code=0)
    assert ok and not issues

    bad_log = "'foo' depends on axioms: [propext, sorryAx]\nfile.lean:3:1: warning: unused"
    bad_ok, bad_issues = verify_lean_log(bad_log, exit_code=1)
    assert not bad_ok
    assert len(bad_issues) >= 3
