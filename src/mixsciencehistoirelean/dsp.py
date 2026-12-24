"""Procedural DSP synthesis, Lyria prompt guard, and EBU R128 mastering helpers."""
from __future__ import annotations

import math
import re
import wave
from pathlib import Path

import numpy as np

from mixsciencehistoirelean.config import (
    MAX_DURATION_DRIFT_S,
    MAX_TAIL_DB,
    POST_FADE_S,
    PURE_TAIL_SILENCE_S,
    SAMPLE_RATE_HZ,
    TARGET_LRA,
    TARGET_LUFS,
    TARGET_TP_DBFS,
)

PHI: float = (1.0 + math.sqrt(5.0)) / 2.0

DEFAULT_BLOCKED_PROMPT_TERMS: tuple[str, ...] = (
    "mozart",
    "debussy",
    "beethoven",
    "bach",
    "chopin",
    "rachmaninoff",
    "tchaikovsky",
    "tchaïkovski",
    "scriabin",
    "scriabine",
    "borodin",
    "borodine",
    "elvis",
    "presley",
    "beatles",
    "disney",
    "mickey",
    "tom and jerry",
    "tom & jerry",
    "hans zimmer",
    "john williams",
    "dan brown",
    "spotify",
    "apple",
    "google",
    "openai",
    "anthropic",
)


def write_stereo_wav(path: Path, left: np.ndarray, right: np.ndarray, sample_rate: int = SAMPLE_RATE_HZ) -> Path:
    """Write normalized float stereo arrays (`[-1, 1]`) as 16-bit PCM WAV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    l_clip = np.clip(left, -0.99, 0.99)
    r_clip = np.clip(right, -0.99, 0.99)
    interleaved = np.empty(l_clip.size * 2, dtype=np.int16)
    interleaved[0::2] = (l_clip * 32767.0).astype(np.int16)
    interleaved[1::2] = (r_clip * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(interleaved.tobytes())
    return path


def synthesize_phi_chime(
    duration_s: float = 3.2,
    base_hz: float = 432.0,
    sample_rate: int = SAMPLE_RATE_HZ,
) -> tuple[np.ndarray, np.ndarray]:
    """Synthesize the crystalline Golden-ratio (phi) transition chime for `VOIX DU CARNET`."""
    num_samples = int(duration_s * sample_rate)
    t_axis = np.linspace(0.0, duration_s, num_samples, endpoint=False)
    freqs = (base_hz, base_hz * PHI, base_hz * PHI * 1.5, base_hz * 2.0)
    amps = (0.42, 0.24, 0.14, 0.11)
    decays = (1.5, 2.1, 2.8, 3.2)

    left = np.zeros(num_samples, dtype=np.float64)
    right = np.zeros(num_samples, dtype=np.float64)
    attack = np.minimum(1.0, t_axis / 0.015)

    for idx, (freq, amp, decay) in enumerate(zip(freqs, amps, decays)):
        env = attack * np.exp(-decay * t_axis)
        detune = 0.002 * (idx - 1.5)
        left += amp * env * np.sin(2.0 * math.pi * freq * (1.0 - detune) * t_axis)
        right += amp * env * np.sin(2.0 * math.pi * freq * (1.0 + detune) * t_axis)

    peak = max(float(np.max(np.abs(left))), float(np.max(np.abs(right))), 1e-9)
    scale = 0.85 / peak
    return left * scale, right * scale


def synthesize_dry_carnet_bed(
    duration_s: float = 12.0,
    base_hz: float = 146.83,
    sample_rate: int = SAMPLE_RATE_HZ,
) -> tuple[np.ndarray, np.ndarray]:
    """Synthesize a dry, matte acoustic pad suitable beneath `VOIX DU CARNET` proofs."""
    num_samples = int(duration_s * sample_rate)
    t_axis = np.linspace(0.0, duration_s, num_samples, endpoint=False)
    slow_lfo = 0.78 + 0.22 * np.sin(2.0 * math.pi * t_axis / duration_s)
    fade_len = min(int(0.6 * sample_rate), num_samples // 4)
    win_fade = np.ones(num_samples, dtype=np.float64)
    if fade_len > 0:
        win_fade[:fade_len] = np.linspace(0.0, 1.0, fade_len)
        win_fade[-fade_len:] = np.linspace(1.0, 0.0, fade_len)

    drone_l = (0.50 * np.sin(2.0 * math.pi * base_hz * t_axis) + 0.18 * np.sin(2.0 * math.pi * base_hz * 1.5 * t_axis)) * slow_lfo
    drone_r = (0.50 * np.sin(2.0 * math.pi * (base_hz + 0.35) * t_axis) + 0.18 * np.sin(2.0 * math.pi * base_hz * 1.5 * t_axis)) * slow_lfo
    return 0.22 * win_fade * drone_l, 0.22 * win_fade * drone_r


def synthesize_ambient_breeze(
    duration_s: float = 8.0,
    seed: int = 20261224,
    sample_rate: int = SAMPLE_RATE_HZ,
) -> tuple[np.ndarray, np.ndarray]:
    """Synthesize gentle smoothed stereo night-breeze ambience using non-shadowing identifiers."""
    rng = np.random.default_rng(seed)
    num_samples = int(duration_s * sample_rate)
    t_axis = np.linspace(0.0, duration_s, num_samples, endpoint=False)

    rn1 = rng.standard_normal(num_samples)
    rn2 = rng.standard_normal(num_samples)
    kernel_len = max(1, int(0.012 * sample_rate))
    kernel = np.hanning(kernel_len)
    kernel /= float(np.sum(kernel))

    smooth_l = np.convolve(rn1, kernel, mode="same")
    smooth_r = np.convolve(rn2, kernel, mode="same")
    gust_env = 0.55 + 0.45 * np.sin(2.0 * math.pi * t_axis / max(duration_s, 1.0))

    fade_len = min(int(0.5 * sample_rate), num_samples // 4)
    win_fade = np.ones(num_samples, dtype=np.float64)
    if fade_len > 0:
        win_fade[:fade_len] = np.linspace(0.0, 1.0, fade_len)
        win_fade[-fade_len:] = np.linspace(1.0, 0.0, fade_len)

    peak = max(float(np.max(np.abs(smooth_l))), float(np.max(np.abs(smooth_r))), 1e-9)
    norm = 0.28 / peak
    return norm * win_fade * gust_env * smooth_l, norm * win_fade * gust_env * smooth_r


def validate_lyria_prompt(
    prompt: str,
    extra_blocked_terms: tuple[str, ...] = (),
) -> tuple[bool, list[str]]:
    """Reject artist, composer, or brand references that trigger Lyria recitation blocks."""
    issues: list[str] = []
    lower = prompt.lower()
    if "no vocals" not in lower and "instrumental" not in lower:
        issues.append("Prompt should explicitly state 'purely instrumental' or 'no vocals'.")
    for term in DEFAULT_BLOCKED_PROMPT_TERMS + extra_blocked_terms:
        if re.search(rf"\b{re.escape(term.lower())}\b", lower):
            issues.append(f"Blocked name/brand detected in Lyria prompt: {term!r}")
    return len(issues) == 0, issues


def build_mastering_filtergraph(
    total_pre_fade_s: float,
    post_fade_s: float = POST_FADE_S,
    pure_tail_silence_s: float = PURE_TAIL_SILENCE_S,
    target_lufs: float = TARGET_LUFS,
    target_tp_dbfs: float = TARGET_TP_DBFS,
    target_lra: float = TARGET_LRA,
) -> str:
    """Build the canonical FFmpeg filtergraph: log fade-out + pure silence BEFORE loudnorm."""
    fade_start = max(0.0, total_pre_fade_s - post_fade_s)
    return (
        f"afade=t=out:st={fade_start:.3f}:d={post_fade_s:.3f}:curve=log,"
        f"apad=pad_dur={pure_tail_silence_s:.3f},"
        f"loudnorm=I={target_lufs:.1f}:TP={target_tp_dbfs:.1f}:LRA={target_lra:.1f}"
    )


def evaluate_master_metrics(
    integrated_lufs: float,
    true_peak_dbfs: float,
    tail_last_half_sec_db: float,
    actual_duration_s: float,
    expected_duration_s: float,
    anomaly_count: int,
    has_cover: bool,
) -> tuple[bool, list[str]]:
    """Check whether a mastered Spotify MP3 satisfies every MixScienceHistoireLean gate."""
    failures: list[str] = []
    if not (-15.0 <= integrated_lufs <= -13.0):
        failures.append(f"Integrated loudness {integrated_lufs:.2f} LUFS outside [-15.0, -13.0]")
    if true_peak_dbfs > -0.5:
        failures.append(f"True peak {true_peak_dbfs:.2f} dBFS exceeds -0.5 dBFS")
    if tail_last_half_sec_db > MAX_TAIL_DB:
        failures.append(f"Tail volume {tail_last_half_sec_db:.1f} dB exceeds {MAX_TAIL_DB:.1f} dB")
    if abs(actual_duration_s - expected_duration_s) > MAX_DURATION_DRIFT_S:
        failures.append(
            f"Duration drift {actual_duration_s - expected_duration_s:+.2f}s exceeds ±{MAX_DURATION_DRIFT_S:.2f}s"
        )
    if anomaly_count != 0:
        failures.append(f"Detected {anomaly_count} chunk anomalies (truncation/repetition)")
    if not has_cover:
        failures.append("Missing embedded 1400x1400 cover stream")
    return len(failures) == 0, failures
