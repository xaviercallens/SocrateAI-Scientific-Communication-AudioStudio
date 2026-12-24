"""Lean 4 annex slicing, axiom/sorry log auditing, and SHA-256 receipts."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

STANDARD_AXIOMS: frozenset[str] = frozenset({"propext", "Classical.choice", "Quot.sound"})

_ANNEX_MARKER_RE = re.compile(
    r"/\-!\s*=+\n\s*ANNEXE\s+A\.(\d+)\s*\|.*?\n=+\s*\-/",
    re.DOTALL,
)
_AXIOMS_LINE_RE = re.compile(r"depends on axioms:\s*\[([^\]]+)\]")


def sha256_file(path: Path) -> str:
    """Compute the lowercase hex SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def slice_lean_annexes(lean_source: str, namespace_name: str | None = None) -> dict[int, str]:
    """Extract `ANNEXE A.1`, `ANNEXE A.2`, ... blocks from a standalone Lean 4 file."""
    normalized = lean_source.replace("\r\n", "\n")
    body = normalized
    if namespace_name:
        ns_start = f"namespace {namespace_name}"
        ns_end = f"end {namespace_name}"
        if ns_start in normalized and ns_end in normalized:
            body = normalized.split(ns_start, 1)[1].split(ns_end, 1)[0]

    markers = list(_ANNEX_MARKER_RE.finditer(body))
    annexes: dict[int, str] = {}
    for idx, match in enumerate(markers):
        num = int(match.group(1))
        end = markers[idx + 1].start() if idx + 1 < len(markers) else len(body)
        annexes[num] = body[match.end() : end].strip()
    return annexes


def verify_lean_log(
    log_text: str,
    exit_code: int = 0,
    allowed_axioms: frozenset[str] = STANDARD_AXIOMS,
) -> tuple[bool, list[str]]:
    """Audit Lean 4 compiler output: zero errors, zero `sorryAx`, standard axioms only."""
    issues: list[str] = []
    if exit_code != 0:
        issues.append(f"Lean exited with non-zero status: {exit_code}")
    if re.search(r":\s*error(?:\s|\(|:)", log_text):
        issues.append("Lean output contains compiler errors.")
    if "sorryAx" in log_text:
        issues.append("Lean output depends on sorryAx.")
    if re.search(r"\bwarning:", log_text):
        issues.append("Lean output contains compiler warnings.")
    for match in _AXIOMS_LINE_RE.finditer(log_text):
        axioms = [ax.strip() for ax in match.group(1).split(",") if ax.strip()]
        non_std = [ax for ax in axioms if ax not in allowed_axioms]
        if non_std:
            issues.append(f"Non-standard axioms detected: {non_std}")
    return len(issues) == 0, issues
