---
name: spotify-audio-mastering-qa
description: >-
  Engineering runbook for high-fidelity Spotify audiobook TTS synthesis,
  phonetic anti-repetition/truncation guarding, copyright-safe Lyria 3.5
  prompt validation, procedural DSP chimes and beds, sidechain mixing,
  two-pass EBU R128 mastering (-14.0 LUFS / -1.0 dBTP), automated audit,
  and mandatory 6-clip direct listening QA with single-chunk hotfix regen.
---

# Spotify Audio Mastering & QA Runbook

Companion engineering skill to `mixsciencehistoirelean-spotify-studio`. Detailed commands and remediation matrix live in [AUDIO_QA_CHECKLIST.md](./references/AUDIO_QA_CHECKLIST.md).

## Core Invariants

1. **Short Chunking & Clean Input (`LL-01`, `LL-02`, `LL-03`)** — `MAX_WORDS_PER_CHUNK = 75`, zero `<short pause>`, deterministic SHA-256 cache key per `(voice_id, model, style, text)`.
2. **Phonetic Watchdog (`SPW_BOUNDS` & `48 s` Cap)** — Reject, retry, and midpoint-split if `duration_s > 48.0` or `duration_s / word_count` falls outside `NARRATEUR [0.17, 0.72]`, `VOIX DU CARNET [0.24, 0.70]`, `GRAND CONTEUR [0.28, 0.82]`.
3. **Lyria 3.5 & DSP Safety (`LL-06`, `LL-07`)** — Run `mixshl validate-prompts` before stem generation; use non-shadowing identifiers (`win_fade` vs `rn1`/`rn2`).
4. **Sidechain, Clean Tail & 2-Pass EBU R128 (`LL-04`)** — Append `4.8 s` log fade-out + `0.8 s` pure digital silence *before* 2-pass FFmpeg `loudnorm=I=-14:TP=-1.0:LRA=11`; encode MP3 `320 kbps`, `44.1 kHz`, embedded `1400×1400` cover.
5. **Automated Master Audit** — Require `I ∈ [-15.0, -13.0]`, `TP <= -0.5 dBFS`, `tail0.5s <= -55.0 dB`, `|drift| <= 0.5 s`, `anom == 0`, and `has_cover == True`.
6. **Mandatory Direct Listening QA (`LL-05`, `LL-13`)** — Listen to Episode 00 first, then 5 targeted clips across Episodes 01–06 (including `-sseof -22` fade-out); hotfix any single mispronounced chunk by deleting only its cached WAV and re-rendering that episode.
