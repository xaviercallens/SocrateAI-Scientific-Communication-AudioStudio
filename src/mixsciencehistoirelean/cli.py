"""Command-line interface (`mixshl`) for the MixScienceHistoireLean studio."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path

from mixsciencehistoirelean.dsp import synthesize_phi_chime, validate_lyria_prompt, write_stereo_wav
from mixsciencehistoirelean.lean_bridge import sha256_file, slice_lean_annexes, verify_lean_log
from mixsciencehistoirelean.parser import audit_script_file


def _cmd_audit_script(args: argparse.Namespace) -> int:
    path = Path(args.script)
    forbidden = tuple(args.forbid or ())
    report = audit_script_file(path, forbidden_terms=forbidden, min_words=args.min_words)
    status = "PASS" if report.passed else "FAIL"
    print(
        f"[{status}] {path.name}: {report.word_count} words | {report.chunk_count} chunks "
        f"(max {report.max_chunk_words}w) | rhythms={report.rhythm_tags} | speakers={report.speakers_seen}"
    )
    for err in report.errors:
        print(f"  - ERROR: {err}")
    return 0 if report.passed else 1


def _cmd_validate_prompts(args: argparse.Namespace) -> int:
    all_ok = True
    for prompt in args.prompts:
        ok, issues = validate_lyria_prompt(prompt)
        print(f"[{'PASS' if ok else 'FAIL'}] {prompt[:80]}")
        for issue in issues:
            print(f"  - {issue}")
        all_ok = all_ok and ok
    return 0 if all_ok else 1


def _cmd_synth_chime(args: argparse.Namespace) -> int:
    left, right = synthesize_phi_chime(duration_s=args.duration, base_hz=args.base_hz)
    out_path = write_stereo_wav(Path(args.out), left, right)
    print(f"[OK] Golden-ratio chime written to {out_path} ({args.duration:.2f}s @ {args.base_hz:.1f} Hz)")
    return 0


def _cmd_verify_lean(args: argparse.Namespace) -> int:
    lean_file = Path(args.lean_file)
    lean_bin = args.lean_bin or shutil.which("lean")
    if not lean_bin:
        print("[FAIL] `lean` binary not found on PATH; pass --lean-bin.")
        return 1
    proc = subprocess.run(
        [lean_bin, str(lean_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    combined = f"{proc.stdout}\n{proc.stderr}"
    ok, issues = verify_lean_log(combined, exit_code=proc.returncode)
    digest = sha256_file(lean_file)
    annexes = slice_lean_annexes(lean_file.read_text(encoding="utf-8"))
    print(f"[{'PASS' if ok else 'FAIL'}] {lean_file.name} | annexes={sorted(annexes)} | sha256={digest}")
    for issue in issues:
        print(f"  - ERROR: {issue}")
    if not ok and combined.strip():
        print(combined.strip())
    return 0 if ok else 1


def _cmd_init_season(args: argparse.Namespace) -> int:
    target = Path(args.studio_dir).expanduser().resolve()
    if args.offload_root:
        backing = Path(args.offload_root).expanduser().resolve() / target.name
        backing.mkdir(parents=True, exist_ok=True)
        if not target.exists() and not target.is_symlink():
            target.parent.mkdir(parents=True, exist_ok=True)
            os.symlink(backing, target)
        root = backing
    else:
        target.mkdir(parents=True, exist_ok=True)
        root = target

    for sub in (
        "docs_source",
        "scripts",
        "formal_lean4",
        "experiments",
        "music_raw_lyria",
        "music_synth",
        "music_stems",
        "cache_tts",
        "manifests",
        "masters_spotify",
        "book",
        "_tmp",
    ):
        (root / sub).mkdir(parents=True, exist_ok=True)
    print(f"[OK] Initialized MixScienceHistoireLean studio at {target} (backing: {root})")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Construct the `mixshl` argument parser."""
    parser = argparse.ArgumentParser(
        prog="mixshl",
        description="MixScienceHistoireLean — Spotify scientific audiobook & Lean 4 studio CLI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit-script", help="Audit a script for chunks, tags, duplicates, and leaks.")
    p_audit.add_argument("script", help="Path to UTF-8 script file.")
    p_audit.add_argument("--forbid", action="append", default=[], help="Forbidden anonymization term (repeatable).")
    p_audit.add_argument("--min-words", type=int, default=1, help="Minimum spoken word count.")
    p_audit.set_defaults(func=_cmd_audit_script)

    p_prompt = sub.add_parser("validate-prompts", help="Validate Lyria 3.5 prompts against blocked names/brands.")
    p_prompt.add_argument("prompts", nargs="+", help="One or more prompt strings to check.")
    p_prompt.set_defaults(func=_cmd_validate_prompts)

    p_chime = sub.add_parser("synth-chime", help="Synthesize the Golden-ratio (phi) Carnet chime WAV.")
    p_chime.add_argument("--out", required=True, help="Output WAV path.")
    p_chime.add_argument("--duration", type=float, default=3.2, help="Chime duration in seconds.")
    p_chime.add_argument("--base-hz", type=float, default=432.0, help="Fundamental frequency in Hz.")
    p_chime.set_defaults(func=_cmd_synth_chime)

    p_lean = sub.add_parser("verify-lean", help="Compile a standalone Lean 4 file and check zero-sorry axioms.")
    p_lean.add_argument("lean_file", help="Path to standalone .lean file.")
    p_lean.add_argument("--lean-bin", default=None, help="Explicit path to `lean` binary.")
    p_lean.set_defaults(func=_cmd_verify_lean)

    p_init = sub.add_parser("init-season", help="Scaffold a new MixScienceHistoireLean season studio.")
    p_init.add_argument("studio_dir", help="Path of the studio directory (or symlink).")
    p_init.add_argument("--offload-root", default=None, help="Large SSD root for symlink backing.")
    p_init.set_defaults(func=_cmd_init_season)

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point returning process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
