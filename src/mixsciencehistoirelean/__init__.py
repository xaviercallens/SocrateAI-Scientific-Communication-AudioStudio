"""MixScienceHistoireLean — Open-source Spotify scientific audiobook & formal-proof studio."""
from __future__ import annotations

from mixsciencehistoirelean.config import (
    DEFAULT_RHYTHM_PROFILES,
    GENRE_PRESETS,
    MAX_RAW_SEG_DURATION_S,
    MAX_WORDS_PER_CHUNK,
    POST_FADE_S,
    PURE_TAIL_SILENCE_S,
    SPW_BOUNDS,
    TARGET_LUFS,
    TARGET_TP_DBFS,
    RhythmProfile,
    StudioConfig,
)
from mixsciencehistoirelean.dsp import (
    PHI,
    build_mastering_filtergraph,
    evaluate_master_metrics,
    synthesize_ambient_breeze,
    synthesize_dry_carnet_bed,
    synthesize_phi_chime,
    validate_lyria_prompt,
)
from mixsciencehistoirelean.lean_bridge import (
    STANDARD_AXIOMS,
    sha256_file,
    slice_lean_annexes,
    verify_lean_log,
)
from mixsciencehistoirelean.parser import (
    VALID_SPEAKERS,
    AuditReport,
    ScriptEvent,
    audit_script_text,
    clean_text_for_tts,
    normalize_rhythm_key,
    parse_script,
    split_paragraph_short,
)
from mixsciencehistoirelean.tts_guard import (
    ChunkQAResult,
    chunk_cache_key,
    estimate_tts_cost_usd,
    evaluate_chunk_qa,
    split_chunk_midpoint,
)

__version__ = "0.1.0"

__all__ = [
    "AuditReport",
    "ChunkQAResult",
    "DEFAULT_RHYTHM_PROFILES",
    "GENRE_PRESETS",
    "MAX_RAW_SEG_DURATION_S",
    "MAX_WORDS_PER_CHUNK",
    "PHI",
    "POST_FADE_S",
    "PURE_TAIL_SILENCE_S",
    "RhythmProfile",
    "SPW_BOUNDS",
    "STANDARD_AXIOMS",
    "ScriptEvent",
    "StudioConfig",
    "TARGET_LUFS",
    "TARGET_TP_DBFS",
    "VALID_SPEAKERS",
    "__version__",
    "audit_script_text",
    "build_mastering_filtergraph",
    "chunk_cache_key",
    "clean_text_for_tts",
    "estimate_tts_cost_usd",
    "evaluate_chunk_qa",
    "evaluate_master_metrics",
    "normalize_rhythm_key",
    "parse_script",
    "sha256_file",
    "slice_lean_annexes",
    "split_chunk_midpoint",
    "split_paragraph_short",
    "synthesize_ambient_breeze",
    "synthesize_dry_carnet_bed",
    "synthesize_phi_chime",
    "validate_lyria_prompt",
    "verify_lean_log",
]
