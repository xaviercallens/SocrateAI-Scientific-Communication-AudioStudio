# Lessons Learnt — MixScienceHistoireLean Audio Studio

> Sixteen evidence-backed lessons (`LL-01`–`LL-16`) distilled from real multi-season Spotify scientific audiobook productions. Every entry follows **Incident → Root Cause → Mechanical Guardrail**.

---

### LL-01 — Mechanical TTS & Stage-Direction Leaks
- **Incident**: Early renders sounded robotic and occasionally read production instructions aloud.
- **Root Cause**: Unfiltered markdown emphasis and editorial notes were passed directly to TTS.
- **Guardrail**: `clean_text_for_tts()` strips emphasis markers and metadata headers; each role uses a dedicated native voice (`NARRATEUR`, `VOIX DU CARNET`, `GRAND CONTEUR`) and explicit `RhythmProfile` (`atempo` + inter-chunk silence).

### LL-02 — Literal Reading of `<short pause>` Tags
- **Incident**: Inline `<short pause>` tags were intermittently read aloud or broke prosody.
- **Root Cause**: Generative TTS models interpret pseudo-SSML angle tags inconsistently.
- **Guardrail**: Hard ban in `audit_script_text()`; all pauses are synthesized as deterministic zero-sample WAV buffers during mixing.

### LL-03 — Long-Chunk Truncation & Spoken Loops
- **Incident**: Paragraphs above ~120 words occasionally truncated early or looped phrases.
- **Root Cause**: Single-shot TTS stability degrades on long text inputs.
- **Guardrail**: Enforce `MAX_WORDS_PER_CHUNK = 75`, validate `SPW_BOUNDS` (`NARRATEUR` `0.17–0.72`, `VOIX DU CARNET` `0.24–0.70`, `GRAND CONTEUR` `0.28–0.82` s/word) and `MAX_RAW_SEG_DURATION_S = 48.0`, retrying and splitting at midpoint on failure.

### LL-04 — Abrupt Endings & Post-Fade Loudness Artifacts
- **Incident**: Naive cuts ended harshly or retained audible bed hum after loudness normalization.
- **Root Cause**: Missing fade-out or applying the fade *after* `loudnorm`.
- **Guardrail**: Append `4.8 s` logarithmic fade-out + `0.8 s` pure digital silence *before* 2-pass FFmpeg `loudnorm=I=-14:TP=-1.0:LRA=11`, asserting `tail0.5s <= -55.0 dB` (typically `-91.0 dB`).

### LL-05 — Subtle Pronunciation Slips Missed by Automated Audits
- **Incident**: A 7/7 automated EBU R128 + duration pass missed a subtle vowel slip on a proper name inside one episode segment.
- **Root Cause**: Numeric telemetry cannot evaluate phoneme naturalness or liaisons.
- **Guardrail**: Mandatory 6-clip direct listening QA (`20–22 s` mono `16 kHz` WAVs covering opening, proper names, large spelled numbers, technical climax, and `-sseof -22` finale). Delete only the offending cached chunk WAV, adjust spelling, re-render that episode, re-audit, and re-listen.

### LL-06 — Lyria 3.5 Copyright / Recitation Filter Blocks
- **Incident**: HTTP 400 `recitation` errors blocked stem generation when prompts referenced composers, performers, or franchises.
- **Root Cause**: Safety filter rejects protected artist, brand, and title associations.
- **Guardrail**: `validate_lyria_prompt()` enforces purely instrumental descriptions (key, BPM, instruments, mood) with zero artist, composer, studio, or brand names.

### LL-07 — NumPy Variable Shadowing in DSP Mixers
- **Incident**: Broadcast crash (`operands could not be broadcast together`) during ambient bed synthesis.
- **Root Cause**: A random noise vector reused the identifier `w2`, shadowing a fade-window array.
- **Guardrail**: Keep distinct naming (`win_fade`/`env` vs `rn1`/`rn2`/`noise_vec`) and cover DSP synthesis with unit tests asserting shape and finite range.

### LL-08 — Root SSD Disk Exhaustion During Audio Batches
- **Incident**: Eight stereo WAV stems, TTS caches, and FFmpeg intermediates quickly fill constrained OS partitions.
- **Root Cause**: Defaulting temporary output to `/tmp` or a small home SSD.
- **Guardrail**: Scaffold studios with `init-season --offload-root <large-ssd>`, always set `TMPDIR=<studio>/_tmp`, reuse a single virtualenv, and clean `_tmp/qa_*.wav` and `_tmp_music/*` after QA.

### LL-09 — Cloud Drive OAuth Testing Mode & Token Hygiene
- **Incident**: Desktop OAuth consent fails with `Error 403: access_denied` when the account is missing from the Testing allow-list.
- **Root Cause**: Unverified External OAuth apps restrict access to declared test users.
- **Guardrail**: Keep `client_secret*.json` and `token*.json` gitignored with `0600` permissions, refresh transparently in code, and never log credentials.

### LL-10 — Lean 4.33+ Standalone Proofs & `omega` Opaque Products
- **Incident**: Integer square-completion failed under `omega` because `4*B*C*x` and `B*(2*C*x)` looked like unrelated opaque atoms; `decide` failed on free variables.
- **Root Cause**: `omega` solves linear arithmetic over opaque nonlinear atoms, and `decide` requires closed propositions.
- **Guardrail**: Factor nonlinear coefficient identities explicitly (`rw [← Int.add_mul, ...]; have h22 : (2 : Int) + 2 = 4 := rfl; rw [h22]`), and enforce `verify_lean_log()` (zero errors, zero `sorryAx`, standard axioms only).

### LL-11 — Strict Pre-TTS & PDF Anonymization Gate
- **Incident**: Private surnames, emails, or vendor trademarks can slip into long multi-episode drafts.
- **Root Cause**: Relying solely on manual reading across 7 scripts + book manuscript.
- **Guardrail**: Run `audit_script_text()` with a configurable blocklist of private surnames, tokens, emails, and vendor names before both TTS rendering and PDF compilation.

### LL-12 — Epistemic Humility, Prior Art & Retraction Logs
- **Incident**: Kernel-verified formalizations can still be un-understood or misstated (echoing Terence Tao's observation that *"a proof can be certified by the kernel without being understood"*).
- **Root Cause**: Treating `0 sorry` as synonymous with settled science or human comprehension.
- **Guardrail**: Label every claim on the 6-tier ladder (`R < X < C < L < B < A`), credit prior authors, record retractions honestly, and model human-transfer verification explicitly in Lean 4 (`examples/MinimalProof.lean`).

### LL-13 — Episode 00 Smoke-Test-First Workflow
- **Incident**: Batch-rendering an entire season before listening wastes API budget if the musical bed or pacing feels off.
- **Root Cause**: Skipping early end-to-end validation.
- **Guardrail**: Render, audit, and listen directly to Episode 00 first before launching Episodes 01–06 in parallel.

### LL-14 — Non-Destructive Cloud Storage Synchronization
- **Incident**: Reusing shared folder names risks overwriting previous seasons.
- **Root Cause**: Mutable shared target directories.
- **Guardrail**: Give each season a unique versioned folder and structured subfolders (`proofs_and_experiments/`, `scripts/`), updating only matching filenames inside that folder.

### LL-15 — Two-Pass XeLaTeX & Visual Page Inspection
- **Incident**: Single-pass LaTeX leaves stale cross-references, and exit code `0` can hide overfull code blocks or tables.
- **Root Cause**: Assuming compilation success implies typographic quality.
- **Guardrail**: Always run 2 XeLaTeX passes, render representative pages with `pdftoppm`, and inspect them visually before publishing.

### LL-16 — Repository Name Collisions & Secret-Scrub Audits
- **Incident**: Creating a new repo without listing existing repos risks colliding with a sibling project (here, the existing `SocrateAI-Scientific-Communication` formal-paper audit repo).
- **Root Cause**: Assuming a name is free from memory alone.
- **Guardrail**: Verify existing repositories first via `gh repo list`, choose a distinct `SocrateAI-Scientific-Communication-AudioStudio` name, and run a strict regex secret/privacy scan expecting `0` matches before `git push`.
