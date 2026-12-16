#!/usr/bin/env python3
"""Spec Ledger CLI for SDD workspaces (stdlib only)."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import re
import sys
from pathlib import Path

DESIGN_DIR = Path("docs/design")
INDEX_FILE = DESIGN_DIR / "index.md"
DELTA_HEADING = "## Implementation Notes & Design Deltas"
FM_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    match = FM_RE.match(text)
    if not match:
        return {}, text
    meta: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, text[match.end():]


def format_frontmatter(meta: dict[str, str]) -> str:
    order = ["spec_id", "title", "status", "depends_on", "target_files", "spec_sha256", "updated_at"]
    lines = ["---"]
    seen = set()
    for key in order:
        if key in meta:
            lines.append(f'{key}: "{meta[key]}"')
            seen.add(key)
    for key, val in meta.items():
        if key not in seen:
            lines.append(f'{key}: "{val}"')
    lines.append("---\n")
    return "\n".join(lines)


def split_intent_and_deltas(body: str) -> tuple[str, str]:
    idx = body.find(DELTA_HEADING)
    if idx == -1:
        return body.strip(), ""
    return body[:idx].strip(), body[idx:].strip()


def compute_sha(intent: str) -> str:
    return hashlib.sha256(intent.encode("utf-8")).hexdigest()[:12]


def find_specs() -> list[Path]:
    if not DESIGN_DIR.exists():
        return []
    return sorted(
        p for p in DESIGN_DIR.glob("DESIGN-*.md")
        if p.is_file() and p.name != "DESIGN-template.md"
    )


def write_index(rows: list[dict[str, str]]) -> None:
    DESIGN_DIR.mkdir(parents=True, exist_ok=True)
    implemented = sum(1 for r in rows if r.get("status", "").lower() == "implemented")
    lines = [
        "---",
        f"total_specs: {len(rows)}",
        f"implemented_specs: {implemented}",
        f'updated_at: "{dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}"',
        "---",
        "# Design Specification Ledger (`docs/design/index.md`)",
        "",
        "Generated and verified by `.agents/skills/spec-ledger/scripts/run.py`. Read this file first before opening individual `DESIGN-*.md` files.",
        "",
        "| Spec ID | File | Status | Depends On | Target Files | Spec SHA |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    if not rows:
        lines.append("| - | *(none yet)* | - | - | - | - |")
    else:
        for r in rows:
            lines.append(
                f"| {r['spec_id']} | [`{r['file']}`]({r['file']}) | `{r['status']}` | {r['depends_on']} | `{r['target_files']}` | `{r['spec_sha256']}` |"
            )
    lines.append("")
    INDEX_FILE.write_text("\n".join(lines), encoding="utf-8")


def cmd_sync() -> int:
    specs = find_specs()
    rows: list[dict[str, str]] = []
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    for path in specs:
        text = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        intent, deltas = split_intent_and_deltas(body)
        sha = compute_sha(intent)
        default_id = f"{path.stem.split('-')[0]}-{path.stem.split('-')[1]}" if "-" in path.stem else path.stem
        meta.setdefault("spec_id", default_id)
        meta.setdefault("title", path.stem)
        meta.setdefault("status", "draft")
        meta.setdefault("depends_on", "none")
        meta.setdefault("target_files", "TBD")
        meta["spec_sha256"] = sha
        meta["updated_at"] = now
        delta_block = deltas if deltas else f"{DELTA_HEADING}\n\n*(No implementation deltas recorded yet.)*"
        rebuilt_body = f"{intent}\n\n{delta_block}\n"
        path.write_text(format_frontmatter(meta) + "\n" + rebuilt_body, encoding="utf-8")
        rows.append({
            "spec_id": meta["spec_id"],
            "file": path.name,
            "status": meta["status"],
            "depends_on": meta["depends_on"],
            "target_files": meta["target_files"],
            "spec_sha256": sha,
        })
    write_index(rows)
    print(f"[spec-ledger] Synced {len(rows)} spec(s) -> {INDEX_FILE}")
    return 0


def cmd_check() -> int:
    specs = find_specs()
    drifted = []
    for path in specs:
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        intent, _ = split_intent_and_deltas(body)
        actual = compute_sha(intent)
        recorded = meta.get("spec_sha256", "")
        if recorded != actual:
            drifted.append((path.name, recorded or "<missing>", actual))
    if drifted:
        print("[spec-ledger] DRIFT DETECTED:")
        for name, rec, act in drifted:
            print(f"  - {name}: recorded={rec}, actual={act}")
        return 1
    print(f"[spec-ledger] OK: {len(specs)} spec(s) verified, 0 drift.")
    return 0


def cmd_append_delta(spec_path: Path, note: str, status: str | None) -> int:
    if not spec_path.exists():
        print(f"[spec-ledger] ERROR: File not found: {spec_path}", file=sys.stderr)
        return 2
    meta, body = parse_frontmatter(spec_path.read_text(encoding="utf-8"))
    intent, deltas = split_intent_and_deltas(body)
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    entry = f"- **[{ts}]** {note.strip()}"
    if not deltas:
        deltas = f"{DELTA_HEADING}\n\n{entry}"
    else:
        deltas = deltas.replace("*(No implementation deltas recorded yet.)*", "").rstrip() + f"\n{entry}"
    if status:
        meta["status"] = status
    meta["updated_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    spec_path.write_text(format_frontmatter(meta) + "\n" + intent + "\n\n" + deltas + "\n", encoding="utf-8")
    return cmd_sync()


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage SDD DESIGN-*.md ledger and drift checks.")
    parser.add_argument("--sync", action="store_true", help="Update hashes and rebuild docs/design/index.md")
    parser.add_argument("--check", action="store_true", help="Verify zero SHA-256 drift across DESIGN-*.md")
    parser.add_argument("--append-delta", type=Path, metavar="SPEC_FILE", help="Append a delta entry to SPEC_FILE")
    parser.add_argument("--note", type=str, default="", help="Delta note text (used with --append-delta)")
    parser.add_argument("--status", type=str, default=None, help="Optional status update (draft|in_progress|implemented)")
    args = parser.parse_args()

    if args.append_delta:
        if not args.note.strip():
            parser.error("--note is required with --append-delta")
        sys.exit(cmd_append_delta(args.append_delta, args.note, args.status))
    if args.sync:
        sys.exit(cmd_sync())
    sys.exit(cmd_check())


if __name__ == "__main__":
    main()
