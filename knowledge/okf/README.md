# Knowledge Catalog OKF Staging Directory (`knowledge/okf/`)

During **Phase 2 (`DESIGN-01`)**, stage your Open Knowledge Format (OKF) Context Set here:

1. Copy the raw business context Markdown files from `inputs/okf-business-context/` into `knowledge/okf/bundle/` (kcmd `layout: okf` reads OKF pages only from `bundle/`).
2. Author `bundle/agents.md` (`type: Knowledge Base Root`) as the agent entry-point router.
3. Author `catalog.yaml` (in this directory, with `layout: okf`) targeting your new Context Set ID (`entryGroup.<PROJECT_ID>.us-central1.<NEW_CONTEXT_SET_ID>`).
4. Publish with the dak `curate-context` skill: it runs `kcmd push --dry-run` first and `kcmd push` only after 2 user approvals.

**Important:** Never modify any pre-existing Context Set listed under `knowledge_catalog.protected_entry_groups`.
