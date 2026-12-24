"""TTS chunk quality watchdog, deterministic cache hashing, and cost estimation."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from mixsciencehistoirelean.config import (
    MAX_RAW_SEG_DURATION_S,
    PRICE_INPUT_TEXT_PER_1M_USD,
    PRICE_OUTPUT_AUDIO_PER_1M_USD,
    SPW_BOUNDS,
)

_CLAUSE_SPLIT_RE = re.compile(r"(?<=[.!?;:,—…»])\s+")


@dataclass(frozen=True)
class ChunkQAResult:
    """Result of validating a raw TTS audio segment against phonetic rate bounds."""

    accepted: bool
    spw: float
    duration_s: float
    reason: str


def evaluate_chunk_qa(
    speaker: str,
    text: str,
    duration_s: float,
    bounds: dict[str, tuple[float, float]] | None = None,
    max_duration_s: float = MAX_RAW_SEG_DURATION_S,
) -> ChunkQAResult:
    """Guard against truncated or looping TTS outputs using seconds-per-word bounds."""
    active_bounds = bounds or SPW_BOUNDS
    word_count = max(len(text.split()), 1)
    spw = duration_s / word_count
    if duration_s <= 0.0:
        return ChunkQAResult(False, spw, duration_s, "empty_or_zero_duration")
    if duration_s > max_duration_s:
        return ChunkQAResult(False, spw, duration_s, f"duration_exceeds_{max_duration_s:.1f}s")
    lo, hi = active_bounds.get(speaker.upper(), (0.17, 0.78))
    if spw < lo:
        return ChunkQAResult(False, spw, duration_s, f"likely_truncated_spw_{spw:.3f}<{lo:.2f}")
    if spw > hi:
        return ChunkQAResult(False, spw, duration_s, f"likely_repeated_spw_{spw:.3f}>{hi:.2f}")
    return ChunkQAResult(True, spw, duration_s, "ok")


def split_chunk_midpoint(text: str) -> tuple[str, str]:
    """Split a rejected chunk near its midpoint on the nearest clause or word boundary."""
    clauses = [c.strip() for c in _CLAUSE_SPLIT_RE.split(text.strip()) if c.strip()]
    if len(clauses) >= 2:
        total_words = sum(len(c.split()) for c in clauses)
        half = total_words / 2.0
        best_idx = 1
        best_diff = float("inf")
        running = 0
        for idx in range(1, len(clauses)):
            running += len(clauses[idx - 1].split())
            diff = abs(running - half)
            if diff < best_diff:
                best_diff = diff
                best_idx = idx
        left = " ".join(clauses[:best_idx]).strip()
        right = " ".join(clauses[best_idx:]).strip()
        if left and right:
            return left, right

    tokens = text.split()
    mid = max(1, len(tokens) // 2)
    return " ".join(tokens[:mid]), " ".join(tokens[mid:])


def chunk_cache_key(voice_id: str, model: str, style: str, text: str) -> str:
    """Return a deterministic SHA-256 cache stem for single-chunk hotfix regeneration."""
    payload = f"{voice_id}\n{model}\n{style}\n{text}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:24]


def estimate_tts_cost_usd(
    input_text_tokens: int,
    output_audio_tokens: int,
    input_rate_per_1m: float = PRICE_INPUT_TEXT_PER_1M_USD,
    output_rate_per_1m: float = PRICE_OUTPUT_AUDIO_PER_1M_USD,
) -> float:
    """Compute estimated Gemini TTS cost in USD from actual token usage."""
    in_cost = (input_text_tokens / 1_000_000.0) * input_rate_per_1m
    out_cost = (output_audio_tokens / 1_000_000.0) * output_rate_per_1m
    return round(in_cost + out_cost, 6)
