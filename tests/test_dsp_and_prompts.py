"""Unit tests for procedural DSP synthesis, Lyria prompt guard, and mastering checks."""
from __future__ import annotations

import numpy as np

from mixsciencehistoirelean.config import GENRE_PRESETS
from mixsciencehistoirelean.dsp import (
    PHI,
    build_mastering_filtergraph,
    evaluate_master_metrics,
    synthesize_ambient_breeze,
    synthesize_dry_carnet_bed,
    synthesize_phi_chime,
    validate_lyria_prompt,
)


def test_phi_chime_shape_and_bounds() -> None:
    left, right = synthesize_phi_chime(duration_s=0.5, sample_rate=8000)
    assert left.shape == (4000,)
    assert right.shape == (4000,)
    assert np.all(np.isfinite(left)) and np.all(np.isfinite(right))
    assert float(np.max(np.abs(left))) <= 0.86
    assert abs(PHI - 1.6180339887) < 1e-6


def test_dry_carnet_and_ambient_breeze_no_shadow_crash() -> None:
    dl, dr = synthesize_dry_carnet_bed(duration_s=1.0, sample_rate=8000)
    bl, br = synthesize_ambient_breeze(duration_s=1.0, sample_rate=8000, seed=42)
    assert dl.shape == dr.shape == (8000,)
    assert bl.shape == br.shape == (8000,)
    assert np.all(np.isfinite(bl)) and float(np.max(np.abs(bl))) < 0.5


def test_all_builtin_genre_presets_pass_lyria_guard() -> None:
    for name, prompt in GENRE_PRESETS.items():
        ok, issues = validate_lyria_prompt(prompt)
        assert ok, f"Preset {name} failed: {issues}"


def test_lyria_guard_blocks_artists_and_brands() -> None:
    ok, issues = validate_lyria_prompt("Purely instrumental piano in the style of Mozart for Spotify.")
    assert not ok
    assert len(issues) >= 2


def test_mastering_filtergraph_places_fade_and_silence_before_loudnorm() -> None:
    graph = build_mastering_filtergraph(total_pre_fade_s=120.0)
    idx_fade = graph.index("afade=")
    idx_pad = graph.index("apad=")
    idx_norm = graph.index("loudnorm=")
    assert idx_fade < idx_pad < idx_norm
    assert "st=115.200:d=4.800:curve=log" in graph
    assert "pad_dur=0.800" in graph


def test_evaluate_master_metrics_pass_and_fail() -> None:
    ok, fails = evaluate_master_metrics(
        integrated_lufs=-14.1,
        true_peak_dbfs=-0.9,
        tail_last_half_sec_db=-91.0,
        actual_duration_s=372.04,
        expected_duration_s=372.00,
        anomaly_count=0,
        has_cover=True,
    )
    assert ok and not fails

    bad_ok, bad_fails = evaluate_master_metrics(
        integrated_lufs=-19.5,
        true_peak_dbfs=-0.1,
        tail_last_half_sec_db=-32.0,
        actual_duration_s=375.0,
        expected_duration_s=372.0,
        anomaly_count=1,
        has_cover=False,
    )
    assert not bad_ok
    assert len(bad_fails) == 6
