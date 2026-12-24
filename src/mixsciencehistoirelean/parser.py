"""Script parser, short-chunk splitter, and pre-TTS anonymization auditor."""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from mixsciencehistoirelean.config import (
    DEFAULT_RHYTHM_PROFILES,
    MAX_WORDS_PER_CHUNK,
    RhythmProfile,
)

VALID_SPEAKERS: frozenset[str] = frozenset({"NARRATEUR", "VOIX DU CARNET", "GRAND CONTEUR"})

DEFAULT_FORBIDDEN_PATTERNS: tuple[str, ...] = (
    r"<\s*short\s+pause\s*>",
    r"\[(?:TODO|FIXME|NOTE|DRAFT)[^\]]*\]",
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    r"\b(?:AIza|GOCSPX|ghp_|gho_)[A-Za-z0-9_-]+",
)

_SPEAKER_RE = re.compile(r"^\s*(NARRATEUR|VOIX DU CARNET|GRAND CONTEUR)\s*(?::|\(|$)", re.IGNORECASE)
_RHYTHM_RE = re.compile(r"^\s*\[RYTHME\s*:\s*([^\]]+)\]\s*$", re.IGNORECASE)
_STAGE_ONLY_RE = re.compile(r"^\s*\[[^\]]+\]\s*$")
_HEADER_SKIP_RE = re.compile(r"^(?:TITRE|VOIX|STYLE|SAISON|SECTION|DUREE|DURÉE|MUSIQUE)\s*:", re.IGNORECASE)
_EMPHASIS_RE = re.compile(r"\*{1,2}([^*]+)\*{1,2}")
_SENT_SPLIT_RE = re.compile(r"(?<=[.!?…»])\s+")
_CLAUSE_SPLIT_RE = re.compile(r"(?<=[;:,—])\s+")


@dataclass
class ScriptEvent:
    """Single parsed speech event or chime cue ready for TTS rendering and mixing."""

    kind: str
    text: str
    speaker: str = ""
    rhythm: str = "lointain et recueilli"
    style: str = ""
    atempo: float = 0.94
    bed_mode: str = "main"
    chunk_pause_s: float = 0.72


@dataclass
class AuditReport:
    """Result of auditing a script before TTS generation."""

    passed: bool
    word_count: int
    chunk_count: int
    max_chunk_words: int
    speakers_seen: list[str]
    rhythm_tags: int
    errors: list[str] = field(default_factory=list)


def normalize_rhythm_key(raw_key: str, profiles: dict[str, RhythmProfile] | None = None) -> str:
    """Map free-form French `[RYTHME : ...]` text onto a known rhythm profile key."""
    active = profiles or DEFAULT_RHYTHM_PROFILES
    norm = re.sub(r"\s+", " ", raw_key.strip().lower())
    if norm in active:
        return norm
    keyword_map: tuple[tuple[tuple[str, ...], str], ...] = (
        (("lointain", "recueilli", "calme", "lent"), "lointain et recueilli"),
        (("intime", "complice", "chaleureux", "ami"), "intime et complice"),
        (("tendre", "lumineux", "souriant", "doux"), "tendre et lumineux"),
        (("grave", "philosophique", "profond", "humble"), "grave et philosophique"),
        (("limpide", "pédagogique", "clair", "carnet"), "limpide et pédagogique"),
        (("ample", "solennel", "conteur", "histoire"), "ample et solennel"),
    )
    for keywords, target in keyword_map:
        if any(k in norm for k in keywords) and target in active:
            return target
    return next(iter(active))


def clean_text_for_tts(text: str) -> str:
    """Remove markdown emphasis and normalize whitespace before sending text to TTS."""
    cleaned = _EMPHASIS_RE.sub(r"\1", text)
    cleaned = re.sub(r"`([^`]+)`", r"\1", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def split_paragraph_short(paragraph: str, max_words: int = MAX_WORDS_PER_CHUNK) -> list[str]:
    """Split a paragraph on sentence (then clause) boundaries so every chunk is <= max_words."""
    cleaned = clean_text_for_tts(paragraph)
    if not cleaned:
        return []
    if len(cleaned.split()) <= max_words:
        return [cleaned]

    sentences = [s.strip() for s in _SENT_SPLIT_RE.split(cleaned) if s.strip()]
    chunks: list[str] = []
    cur: list[str] = []
    cur_words = 0

    for sent in sentences:
        sent_words = len(sent.split())
        if sent_words > max_words:
            if cur:
                chunks.append(" ".join(cur).strip())
                cur = []
                cur_words = 0
            clauses = [c.strip() for c in _CLAUSE_SPLIT_RE.split(sent) if c.strip()]
            cbuf: list[str] = []
            cwords = 0
            for clause in clauses:
                w = len(clause.split())
                if w > max_words:
                    if cbuf:
                        chunks.append(" ".join(cbuf).strip())
                        cbuf = []
                        cwords = 0
                    tokens = clause.split()
                    for idx in range(0, len(tokens), max_words):
                        chunks.append(" ".join(tokens[idx : idx + max_words]))
                    continue
                if cbuf and cwords + w > max_words:
                    chunks.append(" ".join(cbuf).strip())
                    cbuf = [clause]
                    cwords = w
                else:
                    cbuf.append(clause)
                    cwords += w
            if cbuf:
                chunks.append(" ".join(cbuf).strip())
            continue

        if cur and cur_words + sent_words > max_words:
            chunks.append(" ".join(cur).strip())
            cur = [sent]
            cur_words = sent_words
        else:
            cur.append(sent)
            cur_words += sent_words

    if cur:
        chunks.append(" ".join(cur).strip())
    return chunks


def _bed_for_speaker(speaker: str) -> str:
    if speaker == "VOIX DU CARNET":
        return "carnet"
    if speaker == "GRAND CONTEUR":
        return "coda"
    return "main"


def _profile_for_speaker(
    speaker: str,
    rhythm: str,
    profiles: dict[str, RhythmProfile],
) -> RhythmProfile:
    if speaker == "VOIX DU CARNET" and "limpide et pédagogique" in profiles:
        return profiles["limpide et pédagogique"]
    if speaker == "GRAND CONTEUR" and "ample et solennel" in profiles:
        return profiles["ample et solennel"]
    return profiles[rhythm]


def parse_script(
    raw_text: str,
    max_words_per_chunk: int = MAX_WORDS_PER_CHUNK,
    profiles: dict[str, RhythmProfile] | None = None,
) -> list[ScriptEvent]:
    """Parse a MixScienceHistoireLean script into structured speech and chime events."""
    active_profiles = profiles or DEFAULT_RHYTHM_PROFILES
    events: list[ScriptEvent] = []
    speaker = "NARRATEUR"
    rhythm = next(iter(active_profiles))
    buf: list[str] = []
    in_body = False

    def flush() -> None:
        nonlocal buf
        if not buf:
            return
        prof = _profile_for_speaker(speaker, rhythm, active_profiles)
        bed = _bed_for_speaker(speaker)
        for para in buf:
            for chunk in split_paragraph_short(para, max_words=max_words_per_chunk):
                events.append(
                    ScriptEvent(
                        kind="SPEECH",
                        text=chunk,
                        speaker=speaker,
                        rhythm=rhythm,
                        style=prof.style,
                        atempo=prof.atempo,
                        bed_mode=bed,
                        chunk_pause_s=prof.chunk_pause_s,
                    )
                )
        buf = []

    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if not in_body and _HEADER_SKIP_RE.match(stripped):
            continue
        rhythm_match = _RHYTHM_RE.match(stripped)
        if rhythm_match:
            flush()
            rhythm = normalize_rhythm_key(rhythm_match.group(1), active_profiles)
            in_body = True
            continue
        speaker_match = _SPEAKER_RE.match(stripped)
        if speaker_match:
            flush()
            next_speaker = speaker_match.group(1).upper()
            if next_speaker == "VOIX DU CARNET" and speaker != "VOIX DU CARNET":
                events.append(ScriptEvent(kind="CHIME", text="phi_chime", speaker=next_speaker, bed_mode="carnet"))
            speaker = next_speaker
            in_body = True
            continue
        if _STAGE_ONLY_RE.match(stripped):
            continue
        in_body = True
        buf.append(stripped)

    flush()
    return events


def audit_script_text(
    raw_text: str,
    forbidden_terms: tuple[str, ...] = (),
    max_words_per_chunk: int = MAX_WORDS_PER_CHUNK,
    min_words: int = 1,
) -> AuditReport:
    """Validate script hygiene: forbidden leaks, `<short pause>`, duplicates, and chunk bounds."""
    errors: list[str] = []

    for pattern in DEFAULT_FORBIDDEN_PATTERNS:
        matches = re.findall(pattern, raw_text, flags=re.IGNORECASE)
        if matches:
            errors.append(f"Forbidden pattern matched ({pattern}): {matches[0]!r}")

    for term in forbidden_terms:
        if re.search(re.escape(term), raw_text, flags=re.IGNORECASE):
            errors.append(f"Forbidden anonymization term detected: {term!r}")

    rhythm_tags = len(re.findall(r"\[RYTHME\s*:", raw_text, flags=re.IGNORECASE))
    events = parse_script(raw_text, max_words_per_chunk=max_words_per_chunk)
    speech_events = [e for e in events if e.kind == "SPEECH"]

    chunk_lengths = [len(e.text.split()) for e in speech_events]
    word_count = sum(chunk_lengths)
    max_chunk = max(chunk_lengths, default=0)
    speakers_seen = sorted({e.speaker for e in speech_events})

    if word_count < min_words:
        errors.append(f"Spoken word count {word_count} below minimum {min_words}")
    if max_chunk > max_words_per_chunk:
        errors.append(f"Chunk word count {max_chunk} exceeds limit {max_words_per_chunk}")

    for spk in speakers_seen:
        if spk not in VALID_SPEAKERS:
            errors.append(f"Unknown speaker tag: {spk!r}")

    for ev in speech_events:
        if "<" in ev.text or ">" in ev.text:
            errors.append(f"Angle-bracket tag leaked into TTS chunk: {ev.text[:60]!r}")
            break

    norm_paragraphs = [
        clean_text_for_tts(e.text).lower()
        for e in speech_events
        if len(e.text.split()) >= 10
    ]
    dups = [txt for txt, cnt in Counter(norm_paragraphs).items() if cnt > 1]
    if dups:
        errors.append(f"Duplicate chunk detected ({len(dups)}): {dups[0][:60]!r}")

    return AuditReport(
        passed=len(errors) == 0,
        word_count=word_count,
        chunk_count=len(speech_events),
        max_chunk_words=max_chunk,
        speakers_seen=speakers_seen,
        rhythm_tags=rhythm_tags,
        errors=errors,
    )


def audit_script_file(
    script_path: Path,
    forbidden_terms: tuple[str, ...] = (),
    max_words_per_chunk: int = MAX_WORDS_PER_CHUNK,
    min_words: int = 1,
) -> AuditReport:
    """Read a UTF-8 script file and return its `AuditReport`."""
    return audit_script_text(
        script_path.read_text(encoding="utf-8"),
        forbidden_terms=forbidden_terms,
        max_words_per_chunk=max_words_per_chunk,
        min_words=min_words,
    )
