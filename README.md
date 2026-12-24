# SocrateAI — Scientific Communication Audio Studio (`MixScienceHistoireLean`)

[![CI](https://github.com/xaviercallens/SocrateAI-Scientific-Communication-AudioStudio/actions/workflows/ci.yml/badge.svg)](https://github.com/xaviercallens/SocrateAI-Scientific-Communication-AudioStudio/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)](./pyproject.toml)

**`MixScienceHistoireLean`** is an open-source method, toolkit, and Agent Skill suite for producing broadcast-grade Spotify scientific audiobooks where **storytelling, history of science, reproducible computation, and kernel-verified Lean 4 proofs** reinforce each other without hype.

*En français* : **`MixScienceHistoireLean`** formalise la méthode rodée sur les saisons 1 à 9 de *La Cicatrice d'Or / Antigravity* : narration chaleureuse à 3 voix, bandes originales instrumentales sans nom d'artiste, expériences numériques reproductibles, preuves **Lean 4 (`0 sorry`)**, livre PDF **XeLaTeX** et mastering **Spotify `-14,0 LUFS / -1,0 dBTP`**.

> **Sibling repository**: For formal math papers, adversarial reviews, and claim-strength audits, see [`SocrateAI-Scientific-Communication`](https://github.com/xaviercallens/SocrateAI-Scientific-Communication).

---

## Architecture — The Four Pillars

```mermaid
flowchart LR
    A["Scripts (00-04)<br/>6-Beat Narrative + History"] --> B["mixshl audit-script<br/>Anonymization + <=75w + 0 tags"]
    C["5 Seeded Experiments<br/>Positive & Negative Controls"] --> D["2-Pass XeLaTeX Book<br/>(+ Annexes A.1-A.6)"]
    E["Standalone Lean 4<br/>0 sorry, Std Axioms, SHA-256"] --> D
    B --> F["3-Voice Gemini TTS<br/>SPW_BOUNDS + 48s Cap + Cache"]
    G["Lyria 3.5 + DSP Foley<br/>Prompt Guard + Phi Chime"] --> H["Sidechain + 4.8s Log Fade<br/>+ 0.8s Silence + 2-Pass -14 LUFS"]
    F --> H
    H --> I["Automated Audit +<br/>6-Clip Direct Listening QA"]
    I --> J["Spotify MP3 320 kbps<br/>+ Non-Destructive Drive Sync"]
```

| Pillar | Standard |
|---|---|
| **Mix** | 3-voice cast (`NARRATEUR`, `VOIX DU CARNET`, `GRAND CONTEUR`), Lyria 3.5 original instrumental stems (zero artist/brand names), Golden-ratio φ chime & procedural DSP foley, `MAX_WORDS_PER_CHUNK=75`, zero `<short pause>`, phonetic `SPW_BOUNDS`, `4.8 s` log fade + `0.8 s` pure digital silence before 2-pass `loudnorm` (`-14.0 LUFS / -1.0 dBTP`, `320 kbps`, `44.1 kHz`, `1400×1400` cover), mandatory 6-clip direct listening QA. |
| **Science** | 5 deterministic seeded numerical experiments with positive & negative controls, JSON telemetry, explicit prior-art credit, and honest retraction logs. |
| **Histoire** | 6-beat episode arc (poetic opening → field scene → tension/doubt → historical voice-off → dry `Carnet de Preuve` → warm resolution & cliffhanger) plus strict pre-TTS anonymization. |
| **Lean** | Standalone Lean 4.33+ proofs (`0 sorry`, standard axioms `{propext, Classical.choice, Quot.sound}`), SHA-256 receipt, sliced cleanly into XeLaTeX companion book annexes. |

---

## Six-Tier Epistemic Humility Ladder

Every claim spoken or typeset carries an honest tier:

| Tier | Meaning |
|---|---|
| **R** | Rêve / poetic intuition — never presented as proof |
| **X** | Floating-point computation or LLM output — untrusted until verified |
| **C** | Open conjecture |
| **L** | Published peer-reviewed literature (cited with author & year) |
| **B** | Exact arithmetic / interval verification / reproducible experiment |
| **A** | Kernel-checked Lean 4 proof (`0 sorry`, standard axioms, statement reviewed & understood by humans) |

---

## Broadcast & Audio Targets

- **Loudness**: `I = -14.0 LUFS` (audit pass window `[-15.0, -13.0]`)
- **True Peak**: `TP = -1.0 dBTP` (audit pass `<= -0.5 dBFS`)
- **Tail Silence**: `4.8 s` log fade-out + `0.8 s` pure digital silence before 2-pass `loudnorm` (`tail0.5s <= -55.0 dB`, typically `-91.0 dB`)
- **Encoding**: MP3 `320 kbps`, `44.1 kHz`, embedded `1400×1400` JPEG/PNG cover
- **Musical Genre Presets**: `classic_chamber`, `russian_focus`, `rock_thriller`, `cartoon_comedy`, `roaring_twenties_jazz`, `prohibition_noir`, `cosmos_nature`

---

## Quickstart (`mixshl` CLI)

```bash
git clone https://github.com/xaviercallens/SocrateAI-Scientific-Communication-AudioStudio.git
cd SocrateAI-Scientific-Communication-AudioStudio
python3 -m pip install -e ".[dev]"

# 1. Audit a sample script (anonymization, chunk <=75w, zero <short pause>, duplicates)
mixshl audit-script examples/sample_ep00.txt

# 2. Validate a Lyria 3.5 prompt (zero artist, composer, or brand names)
mixshl validate-prompts "Purely instrumental warm felt piano and cello at 68 BPM, clean midrange pocket."

# 3. Synthesize the signature Golden-ratio (phi) chime WAV
mixshl synth-chime --out chime_phi.wav

# 4. Verify a standalone Lean 4 file (0 sorry, standard axioms only, SHA-256)
mixshl verify-lean examples/MinimalProof.lean

# 5. Scaffold a new season studio (optionally offloaded via symlink)
mixshl init-season my_season_studio

# Run the test suite
pytest -v
```

See [`examples/voices.example.json`](./examples/voices.example.json) for configuring your own TTS voice IDs locally (keep live `voices*.json`, OAuth tokens, and API keys gitignored!).

---

## Portable Agent Skills (Antigravity & Claude Code)

This repository ships two portable skills under `.agents/skills/`:
- [`mixsciencehistoirelean-spotify-studio`](./.agents/skills/mixsciencehistoirelean-spotify-studio/SKILL.md) — End-to-end 8-phase season production runbook & style guide.
- [`spotify-audio-mastering-qa`](./.agents/skills/spotify-audio-mastering-qa/SKILL.md) — TTS guarding, DSP mastering, EBU R128 audit, and 6-clip direct listening QA checklist.

Install into Antigravity or Claude Code by copying/symlinking the folders under `.agents/skills/` into your shared skills directory.

---

## Lessons Learnt

[`LESSONS_LEARNT.md`](./LESSONS_LEARNT.md) records 16 concrete incidents (`LL-01`–`LL-16`) from real audio productions — from `<short pause>` vocalization and NumPy variable shadowing to subtle pronunciation hotfixes and Lean 4 `omega` product lemmas — each paired with the mechanical guardrail implemented in this package.

## License

MIT License — see [`LICENSE`](./LICENSE).
