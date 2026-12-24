"""Configuration constants, rhythm profiles, and genre presets for MixScienceHistoireLean."""
from __future__ import annotations

from dataclasses import dataclass, field


MAX_WORDS_PER_CHUNK: int = 75
MAX_RAW_SEG_DURATION_S: float = 48.0
SAMPLE_RATE_HZ: int = 44100

INTRO_SILENCE_S: float = 3.4
OUTRO_BREATH_S: float = 1.6
OUTRO_CODA_S: float = 7.0
POST_FADE_S: float = 4.8
PURE_TAIL_SILENCE_S: float = 0.8

TARGET_LUFS: float = -14.0
TARGET_TP_DBFS: float = -1.0
TARGET_LRA: float = 11.0
MAX_TAIL_DB: float = -55.0
MAX_DURATION_DRIFT_S: float = 0.5

MAIN_BED_GAIN: float = 0.145
CARNET_BED_GAIN: float = 0.045
CODA_BED_GAIN: float = 0.135

DEFAULT_TTS_MODEL: str = "gemini-3.8-flash-tts"
PRICE_INPUT_TEXT_PER_1M_USD: float = 0.50
PRICE_OUTPUT_AUDIO_PER_1M_USD: float = 9.00

SPW_BOUNDS: dict[str, tuple[float, float]] = {
    "NARRATEUR": (0.17, 0.72),
    "VOIX DU CARNET": (0.24, 0.70),
    "GRAND CONTEUR": (0.28, 0.82),
}


@dataclass(frozen=True)
class RhythmProfile:
    """Speaking style, tempo adjustment, and inter-chunk breath pause."""

    style: str
    atempo: float
    chunk_pause_s: float


DEFAULT_RHYTHM_PROFILES: dict[str, RhythmProfile] = {
    "lointain et recueilli": RhythmProfile(
        style="quiet, tender, gently melancholic, contemplative late-night French literary storytelling",
        atempo=0.94,
        chunk_pause_s=0.72,
    ),
    "intime et complice": RhythmProfile(
        style="warm, sincere, affectionate, rediscovered-friendship French storytelling",
        atempo=0.98,
        chunk_pause_s=0.56,
    ),
    "tendre et lumineux": RhythmProfile(
        style="radiant, grateful, serene, softly smiling French starlight storytelling",
        atempo=0.97,
        chunk_pause_s=0.60,
    ),
    "grave et philosophique": RhythmProfile(
        style="humble, lucid, thoughtful, restrained French philosophical-science storytelling",
        atempo=0.95,
        chunk_pause_s=0.66,
    ),
    "limpide et pédagogique": RhythmProfile(
        style="clear, calm, precise, approachable French mathematical exposition",
        atempo=0.98,
        chunk_pause_s=0.60,
    ),
    "ample et solennel": RhythmProfile(
        style="deep, noble, compassionate, unhurried French cosmic-history storyteller",
        atempo=0.93,
        chunk_pause_s=0.80,
    ),
}


GENRE_PRESETS: dict[str, str] = {
    "classic_chamber": (
        "Purely instrumental, no vocals, no lyrics. Intimate felt upright piano, warm acoustic cello, "
        "and delicate harp harmonics at 68 BPM, clean midrange pocket for French voiceover."
    ),
    "russian_focus": (
        "Purely instrumental, no vocals, no lyrics. Deep contemplative piano chords, legato low strings, "
        "and subtle warm harmonic drone at 62 BPM for calm mathematical reflection."
    ),
    "rock_thriller": (
        "Purely instrumental, no vocals, no lyrics. Vintage warm electric guitar twang, muted bass pulse, "
        "and crisp dry brushed snare at 96 BPM with international espionage tension."
    ),
    "cartoon_comedy": (
        "Purely instrumental, no vocals, no lyrics. Playful pizzicato strings, jaunty bassoon, "
        "light marimba and woodblock at 118 BPM for cheerful inventive humor."
    ),
    "roaring_twenties_jazz": (
        "Purely instrumental, no vocals, no lyrics. Warm walking upright bass, muted brass whispers, "
        "soft brush cymbals and vintage parlor piano at 104 BPM for academic mystery."
    ),
    "prohibition_noir": (
        "Purely instrumental, no vocals, no lyrics. Smoky low saxophone ambience, slow walking double bass, "
        "and sparse dark upright piano at 74 BPM for late-night noir suspense."
    ),
    "cosmos_nature": (
        "Purely instrumental, no vocals, no lyrics. Vast glowing harmonic glass pads, distant felt piano, "
        "soft low cello drone and serene celestial shimmer at 64 BPM beneath deep night stars."
    ),
}


@dataclass(frozen=True)
class StudioConfig:
    """Broadcast and chunking parameters for a MixScienceHistoireLean season."""

    sample_rate_hz: int = SAMPLE_RATE_HZ
    max_words_per_chunk: int = MAX_WORDS_PER_CHUNK
    max_raw_seg_duration_s: float = MAX_RAW_SEG_DURATION_S
    post_fade_s: float = POST_FADE_S
    pure_tail_silence_s: float = PURE_TAIL_SILENCE_S
    target_lufs: float = TARGET_LUFS
    target_tp_dbfs: float = TARGET_TP_DBFS
    target_lra: float = TARGET_LRA
    main_bed_gain: float = MAIN_BED_GAIN
    carnet_bed_gain: float = CARNET_BED_GAIN
    coda_bed_gain: float = CODA_BED_GAIN
    tts_model: str = DEFAULT_TTS_MODEL
    rhythm_profiles: dict[str, RhythmProfile] = field(
        default_factory=lambda: dict(DEFAULT_RHYTHM_PROFILES)
    )
