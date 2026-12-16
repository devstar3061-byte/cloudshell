#!/usr/bin/env python3
"""Lightweight defense-in-depth PreToolUse guardrails for SDD workspaces.

Complements Antigravity's OS-level sandbox by catching common accidental
destructive or policy-violating actions before tool execution:
  1. Direct recursive rm on root/home/workspace directories and destructive Git/SQL/GCP commands.
  2. Hardcoded API keys, private keys, or service-account JSON payloads.
  3. Mutating commands targeting protected Knowledge Catalog entry groups
     declared in agent-config.json.
  4. Runtime code inside src/ referencing eval_only_datasets declared in
     agent-config.json.
"""
from __future__ import annotations

import json
import posixpath
import re
import shlex
import sys
from pathlib import Path

DANGEROUS_RM_ROOTS = {
    "", "/", "/*", "~", "~/*", "$HOME", "$HOME/*", "${HOME}", "${HOME}/*",
    "$PWD", "$PWD/*", "${PWD}", "${PWD}/*", ".", "./*", "..", "../*", "*",
}

DESTRUCTIVE_REGEX_PATTERNS = [
    (r"\bgit\b.*\bpush\b.*(?:\s--force(?:=|\b)|\s-[a-zA-Z]*f[a-zA-Z]*\b|\s\+[A-Za-z0-9_./:-]+)", "Blocked git push --force or +refspec."),
    (r"\bgit\b.*\breset\b.*\s--hard\b", "Blocked git reset --hard."),
    (r"\bgit\b.*\bclean\b.*\s-[a-zA-Z]*f[a-zA-Z]*\b", "Blocked git clean -f."),
    (r"\b(DROP\s+TABLE|DROP\s+SCHEMA|DROP\s+DATASET|TRUNCATE\s+TABLE|DELETE\s+FROM)\b", "Blocked destructive SQL DDL/DML."),
    (r"\bgcloud\b.*\bprojects\s+delete\b", "Blocked gcloud projects delete."),
    (r"\bgcloud\b.*\bdataplex\s+entry-groups\s+delete\b", "Blocked entry-group deletion without explicit manual run."),
    (r"\bgcloud\b.*\biam\s+service-accounts\s+keys\s+create\b", "Blocked static service-account JSON key creation."),
]

SECRET_PATTERNS = [
    (r"AIza[0-9A-Za-z_\-]{35}", "Detected potential Google API key literal."),
    (r"-----BEGIN (RSA |EC |OPENSSH |)PRIVATE KEY-----", "Detected private key block."),
    (r'"type"\s*:\s*"service_account"', "Detected embedded service-account JSON key."),
]

PROTECTED_MUTATION_RE = re.compile(
    r"\b(delete|update|patch|push|set-iam-policy|add-iam-policy-binding|remove-iam-policy-binding)\b",
    re.IGNORECASE,
)

SHELL_NAMES = {"sh", "bash", "zsh", "dash", "ksh"}
SHELL_KEYWORDS = {"if", "then", "else", "elif", "fi", "do", "done", "while", "until", "!", "{", "}"}
WRAPPER_OPTS_WITH_ARG = {
    "sudo": {"-u", "-g", "-C", "-D", "-R", "-T", "-h", "-p"},
    "timeout": {"-k", "-s", "--kill-after", "--signal"},
    "env": {"-u", "-C", "--unset", "--chdir"},
    "nice": {"-n", "--adjustment"},
    "ionice": {"-c", "-n"},
    "command": set(),
    "time": {"-f", "--format", "-o", "--output"},
    "exec": {"-a"},
    "nohup": set(),
}


def load_config() -> dict:
    cfg = Path("agent-config.json")
    if cfg.exists():
        try:
            return json.loads(cfg.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def block(reason: str) -> None:
    sys.stderr.write(f"[SDD GUARDRAIL BLOCKED] {reason}\n")
    sys.exit(2)


def normalize_cmd(cmd: str) -> str:
    return re.sub(r"\\\r?\n", " ", cmd)


def split_shell_segments(cmd: str) -> list[list[str]]:
    segments: list[list[str]] = []
    for part in re.split(r"(?:&&|\|\||[;&\n|()`])", cmd):
        part = part.strip()
        if not part:
            continue
        try:
            tokens = shlex.split(part, posix=True)
        except ValueError:
            tokens = part.split()
        if tokens:
            segments.append(tokens)
    return segments


def is_dangerous_rm_target(raw: str) -> bool:
    cleaned = raw.strip("'\"")
    if not cleaned:
        return False
    collapsed = re.sub(r"/+", "/", cleaned)
    norm = posixpath.normpath(collapsed)
    if cleaned in DANGEROUS_RM_ROOTS or collapsed in DANGEROUS_RM_ROOTS or norm in DANGEROUS_RM_ROOTS:
        return True
    if norm.rstrip("/") in DANGEROUS_RM_ROOTS:
        return True
    if norm.endswith("/*") and (norm[:-2] or "/") in DANGEROUS_RM_ROOTS:
        return True
    return False


def unwrap_prefix(tokens: list[str], depth: int) -> list[str]:
    idx = 0
    while idx < len(tokens):
        tok = tokens[idx]
        if tok in SHELL_KEYWORDS or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok):
            idx += 1
            continue
        base = Path(tok).name
        if base == "eval":
            check_command_tokens(" ".join(tokens[idx + 1:]), depth + 1)
            return []
        if base in WRAPPER_OPTS_WITH_ARG:
            opts_with_arg = WRAPPER_OPTS_WITH_ARG[base]
            idx += 1
            while idx < len(tokens) and tokens[idx].startswith("-"):
                opt = tokens[idx]
                if opt == "--":
                    idx += 1
                    break
                if base == "env" and opt in {"-S", "--split-string"} and idx + 1 < len(tokens):
                    check_command_tokens(tokens[idx + 1], depth + 1)
                    idx += 2
                    continue
                if base == "env" and opt.startswith("--split-string="):
                    check_command_tokens(opt.split("=", 1)[1], depth + 1)
                    idx += 1
                    continue
                if opt in opts_with_arg:
                    idx += 2
                else:
                    idx += 1
            if base == "timeout" and idx < len(tokens):
                idx += 1
            continue
        break
    return tokens[idx:]


def check_command_tokens(cmd: str, depth: int = 0) -> None:
    if depth > 4:
        return
    norm_cmd = normalize_cmd(cmd)
    for raw_tokens in split_shell_segments(norm_cmd):
        tokens = unwrap_prefix(raw_tokens, depth)
        if not tokens:
            continue
        exe = Path(tokens[0]).name
        rest = tokens[1:]

        if exe in SHELL_NAMES:
            for i, tok in enumerate(rest):
                if tok.startswith("-") and "c" in tok and not tok.startswith("--") and i + 1 < len(rest):
                    check_command_tokens(rest[i + 1], depth + 1)
            continue

        if exe == "rm":
            has_r = False
            targets: list[str] = []
            end_opts = False
            for tok in rest:
                if tok == "--":
                    end_opts = True
                    continue
                if not end_opts and tok.startswith("--"):
                    if tok == "--recursive":
                        has_r = True
                elif not end_opts and tok.startswith("-") and tok != "-":
                    if "r" in tok or "R" in tok:
                        has_r = True
                else:
                    targets.append(tok)
            if has_r:
                for tgt in targets:
                    if is_dangerous_rm_target(tgt):
                        block(f"Blocked recursive destructive rm targeting '{tgt}'.")

        elif exe == "bq":
            for tok in rest:
                if tok == "rm":
                    block("Blocked bq rm command.")


def extract_write_content(args: dict) -> str:
    parts: list[str] = []
    for key in ("Content", "Replacement", "CodeContent", "ReplacementContent", "content"):
        val = args.get(key)
        if isinstance(val, str) and val:
            parts.append(val)
    chunks = args.get("ReplacementChunks")
    if isinstance(chunks, list):
        for ch in chunks:
            if isinstance(ch, dict):
                rc = ch.get("ReplacementContent")
                if isinstance(rc, str) and rc:
                    parts.append(rc)
    return "\n".join(parts)


def main() -> None:
    raw = sys.stdin.read()
    if not raw.strip():
        sys.exit(0)
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        sys.exit(0)

    tool = str(payload.get("tool_name") or payload.get("toolName") or "")
    args = payload.get("tool_input") or payload.get("arguments") or payload.get("args") or {}
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except Exception:
            args = {"raw": args}

    cfg = load_config()
    protected_egs = cfg.get("knowledge_catalog", {}).get("protected_entry_groups", []) or []
    eval_only_ds = cfg.get("bigquery", {}).get("eval_only_datasets", []) or []

    if tool == "run_command":
        cmd = str(args.get("CommandLine") or args.get("command") or "")
        norm_cmd = normalize_cmd(cmd)
        check_command_tokens(norm_cmd)
        for pat, msg in DESTRUCTIVE_REGEX_PATTERNS:
            if re.search(pat, norm_cmd, re.IGNORECASE | re.DOTALL):
                block(msg)
        for eg in protected_egs:
            if eg and not eg.startswith("<") and eg in norm_cmd:
                if PROTECTED_MUTATION_RE.search(norm_cmd):
                    block(f"Blocked mutating command targeting protected entry group '{eg}'.")
        for pat, msg in SECRET_PATTERNS:
            if re.search(pat, cmd):
                block(msg)

    elif tool in {"write_file", "edit_file", "write_to_file", "replace_file_content", "multi_replace_file_content"}:
        path = str(args.get("Path") or args.get("TargetFile") or args.get("path") or "")
        content = extract_write_content(args)
        for pat, msg in SECRET_PATTERNS:
            if re.search(pat, content):
                block(f"{msg} (target: {path})")
        norm_path = path.replace("\\", "/")
        if "/src/" in norm_path or norm_path.startswith("src/"):
            for ds in eval_only_ds:
                if ds and not ds.startswith("<") and ds in content:
                    block(f"Runtime file '{path}' must not reference eval-only dataset '{ds}'.")

    sys.exit(0)


if __name__ == "__main__":
    main()
