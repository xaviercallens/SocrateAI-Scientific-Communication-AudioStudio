---
name: mixsciencehistoirelean-spotify-studio
description: >-
  End-to-end runbook for producing a Spotify scientific audiobook season in the
  MixScienceHistoireLean style: 3-voice native cast, 6-beat narrative-history-proof
  structure, 5 deterministic numerical experiments, standalone 0-sorry Lean 4
  proofs, 2-pass XeLaTeX companion book, Lyria 3.5 original stems, EBU R128
  mastering (-14 LUFS / -1.0 dBTP), 6-clip direct listening QA, and
  non-destructive cloud storage delivery.
---

# MixScienceHistoireLean — Spotify Scientific Audio Studio

Canonical style name: **`MixScienceHistoireLean`** (alias `mixsciencehistoirelean`), uniting four pillars:

1. **Mix** — 3-voice cast (`NARRATEUR`, `VOIX DU CARNET`, `GRAND CONTEUR`), Lyria 3.5 instrumental stems (zero artist/brand names), Golden-ratio φ chime & procedural DSP foley, `<= 75`-word chunks, zero `<short pause>`, `4.8 s` log fade + `0.8 s` pure digital silence before 2-pass EBU R128 (`-14.0 LUFS / -1.0 dBTP`), `320 kbps` MP3 `44.1 kHz`, `1400×1400` cover, mandatory 6-clip direct audio listening QA.
2. **Science** — 5 seeded reproducible numerical experiments with JSON telemetry, explicit prior-art citations, retraction logs, and the 6-tier epistemic humility ladder (`R < X < C < L < B < A`).
3. **Histoire** — 6-beat episode arc (poetic opening → field scene → tension/doubt → historical voice-off → dry `Carnet de Preuve` → warm resolution & cliffhanger) plus strict pre-TTS anonymization.
4. **Lean** — Standalone `0 sorry` Lean 4.33+ proofs (standard axioms only: `propext`, `Classical.choice`, `Quot.sound`), SHA-256 receipt, automatically sliced into Annexes A.1–A.6 of a 2-pass XeLaTeX PDF.

References:
- Style blueprint & genre presets: [STYLE_GUIDE_MIXSCIENCEHISTOIRELEAN.md](./references/STYLE_GUIDE_MIXSCIENCEHISTOIRELEAN.md)
- Detailed mastering, DSP & QA runbook: `spotify-audio-mastering-qa` skill
- Lessons learned (`LL-01`..`LL-16`): `LESSONS_LEARNT.md` at repository root
- CLI: `mixshl` (`audit-script`, `validate-prompts`, `synth-chime`, `verify-lean`, `init-season`)

## 8-Phase Production Runbook

1. **Workspace & Disk Hygiene (`LL-08`)** — Scaffold with `mixshl init-season <name> --offload-root <large-ssd>`, reuse a single `.venv`, and set `TMPDIR=<studio>/_tmp`.
2. **Research, Humility Ladder & Cover Art (`LL-11`, `LL-12`)** — Ground every claim across `R < X < C < L < B < A`, cite prior art, anonymize living collaborators strictly, and generate a `1400×1400` square cover.
3. **5 Seeded Numerical Verification Experiments** — Run a deterministic script with positive and negative controls and require `all_passed: true`.
4. **Standalone Lean 4.33+ Proofs (`LL-10`)** — Write `ANNEXE A.1`..`ANNEXE A.6` in a self-contained `.lean` file and validate via `mixshl verify-lean <file>.lean` (`0 sorry`, zero warnings, standard axioms only, SHA-256 receipt).
5. **Scripts (`00`–`04`) & 2-Pass XeLaTeX Book (`05`) (`LL-01`, `LL-02`, `LL-11`, `LL-15`)** — Follow the 6-beat arc, audit every script via `mixshl audit-script`, slice Lean annexes into Doc 05, compile 2 XeLaTeX passes, and inspect rendered PNG pages visually.
6. **Original Music Stems & Procedural DSP (`LL-06`, `LL-07`)** — Validate Lyria 3.5 prompts with `mixshl validate-prompts` (zero artist/brand names), synthesize the φ chime (`mixshl synth-chime`) and dry `Carnet` bed, and avoid NumPy variable shadowing.
7. **Episode 00 Smoke Test → Full Render & Direct Audio QA (`LL-03`, `LL-04`, `LL-05`, `LL-13`)** — Render, audit, and directly listen to Episode 00 first. Render Episodes 01–06 with `SPW_BOUNDS`, `48 s` cap, `4.8 s` log fade + `0.8 s` pure silence, and 2-pass `-14.0 LUFS / -1.0 dBTP`. Listen directly to 6 targeted clips and hotfix any single cached chunk if needed.
8. **Non-Destructive Cloud Delivery (`LL-09`, `LL-14`)** — Upload into a dedicated versioned folder without touching earlier seasons, keeping OAuth tokens and live voice configs strictly gitignored.
