# MixScienceHistoireLean — Style Guide & Blueprint

## 1. Narrative Identity (The Four Pillars)

| Pillar | Purpose | Non-Negotiable Standard |
|---|---|---|
| **Mix** | Cinema-for-the-ears intimacy | 3 native voices, original Lyria 3.5 stems, φ chime, `-14.0 LUFS / -1.0 dBTP`, `320 kbps` MP3, `4.8 s` log fade + `0.8 s` silence |
| **Science** | Honest, reproducible claims | 5 seeded experiments (with negative controls), prior-art credit, retraction log, 6-tier humility ladder |
| **Histoire** | Human & civilizational depth | 6-beat arc, real historical context, warmth and friendship |
| **Lean** | Machine-checked integrity | Standalone Lean 4.33+ file (`0 sorry`, standard axioms only), SHA-256 receipt, sliced directly into XeLaTeX PDF |

## 2. The 6-Beat Episode Structure

1. **Ouverture poétique sobre** (30–45 s): Sensory image setting the emotional key.
2. **Ancrage humain & terrain**: Living scene with friends, mentors, or laboratory setting.
3. **Montée de l'énigme / tension / doute**: Scientific obstacle, controversy, or honest AI error.
4. **Voix off historique (`GRAND CONTEUR`)**: Perspective across centuries of science history.
5. **Carnet de Preuve (`VOIX DU CARNET`, tapis acoustique sec)**: Clear explanation of one verified theorem or experiment using everyday analogies.
6. **Résolution & relance musicale**: Human warmth, transition to next episode, and clean fade into silence.

## 3. Three-Voice Cast Architecture

| Speaker Tag | Role & Timbre | Bed Mode | `SPW_BOUNDS` (s/word) |
|---|---|---|---|
| `NARRATEUR` | Warm, grave, literary storyteller | `main` (`gain ≈ 0.145`) | `(0.17, 0.72)` |
| `VOIX DU CARNET` | Lucid, dry, crystalline physicist voice | `carnet` (`gain ≈ 0.045`) + φ chime | `(0.24, 0.70)` |
| `GRAND CONTEUR` | Deep, noble, unhurried sage of science history | `coda` (`gain ≈ 0.135`) | `(0.28, 0.82)` |

Keep concrete voice IDs in a local gitignored `voices.json` file modeled on `examples/voices.example.json`.

## 4. Six Emotional Rhythm Profiles

| Profile Key | Emotional Tone | `atempo` | `chunk_pause_s` |
|---|---|---|---|
| `lointain et recueilli` | Quiet, contemplative, gently melancholic | `0.94` | `0.72` |
| `intime et complice` | Warm, sincere, rediscovered friendship | `0.98` | `0.56` |
| `tendre et lumineux` | Radiant, grateful, serene starlight | `0.97` | `0.60` |
| `grave et philosophique` | Humble, lucid, restrained reflection | `0.95` | `0.66` |
| `limpide et pédagogique` | Clear, calm mathematical exposition | `0.98` | `0.60` |
| `ample et solennel` | Deep, noble historical storyteller | `0.93` | `0.80` |

## 5. Genre Musical Presets (Lyria 3.5 — Zero Artist/Brand Names)

Available presets in `mixsciencehistoirelean.config.GENRE_PRESETS`:
- `classic_chamber`
- `russian_focus`
- `rock_thriller`
- `cartoon_comedy`
- `roaring_twenties_jazz`
- `prohibition_noir`
- `cosmos_nature`

## 6. Six-Tier Epistemic Humility Ladder

- **R** — Rêve / intuition poétique
- **X** — Sortie flottante ou proposition IA (untrusted until checked)
- **C** — Conjecture ouverte
- **L** — Littérature publiée et citée avec auteurs/année
- **B** — Calcul exact / arithmétique par intervalles / expérience reproductible
- **A** — Certifié au noyau Lean 4 (`0 sorry`, axiomes standards, énoncé compris par un humain)
