---
name: spec-ledger
description: Indexes modular docs/design/DESIGN-*.md specifications, tracks SHA-256 hashes of immutable human intent, updates docs/design/index.md, checks for spec drift, and appends timestamped implementation deltas.
---

# Spec Ledger (`spec-ledger`)

Use this skill whenever creating, modifying, or completing a `docs/design/DESIGN-*.md` file.

## Commands

```bash
# Recompute SHA-256 hashes of human intent, update YAML frontmatter, and rebuild docs/design/index.md
python3 .agents/skills/spec-ledger/scripts/run.py --sync

# Verify zero drift between stored spec_sha256 and current human-intent body (exits non-zero on drift)
python3 .agents/skills/spec-ledger/scripts/run.py --check

# Append an audit note under "## Implementation Notes & Design Deltas" without altering human intent
# (the spec file must already exist; new specs are created from docs/design/DESIGN-template.md)
python3 .agents/skills/spec-ledger/scripts/run.py --append-delta docs/design/DESIGN-0N-<slug>.md --note "Pushed Context Set and verified 0 drift."
```

## Contract

- Everything **above** `## Implementation Notes & Design Deltas` (excluding YAML frontmatter) is the **immutable human-intent body** hashed into `spec_sha256`.
- `DESIGN-template.md` is automatically excluded from ledger hashing.
- Never edit human intent when recording implementation workarounds; always append to `## Implementation Notes & Design Deltas`.
