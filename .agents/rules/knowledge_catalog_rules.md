# Rule: Knowledge Catalog & OKF Standards

- **MUST** provision and maintain the hackathon Context Set strictly as `thelook-hackathon-context` in region **`us-central1`** (display name `TheLook Hackathon Context`; zero `&` characters).
- **NEVER** modify, overwrite, push to, or delete the protected entry group **`thelook-context`** declared in `agent-config.json -> knowledge_catalog.protected_entry_groups`.
- **MUST** manage semantic context strictly as Open Knowledge Format (OKF) Markdown pages under `knowledge/okf/bundle/` (`agents.md`, `01-commercial-kpi-definitions.md`, `02-operations-and-fulfillment-rules.md`), with the kcmd manifest `catalog.yaml` kept at `knowledge/okf/`.
- **MUST** publish the Context Set through the dak plugin `curate-context` skill, which wraps `kcmd` (`init`, `pull`, `push --dry-run`, `push`), shows the dry-run plan first, and publishes only after 2 explicit user approval gates.
- **NEVER** replace `kcmd` with direct Knowledge Catalog MCP write calls to create or update Context Set content.
- **MUST** configure Knowledge Catalog MCP (`https://dataplex.googleapis.com/mcp`) inside `src/thelook_commerce_advisor/` with explicit scoping to `thelook-hackathon-context` (read-only retrieval).
- **CLI Environment Reminder:** `curate-context` looks for `kcmd` on `PATH` or `$HOME/.local/bin/kcmd` and asks before installing the official `@google-cloud/kcmd`. When `kcmd` runs, set `CLOUDSDK_CORE_PROJECT=<YOUR_GCP_PROJECT_ID>` and `CLOUDSDK_COMPUTE_REGION=us-central1` alongside valid ADC credentials.
