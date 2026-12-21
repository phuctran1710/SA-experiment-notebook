# Reflection paragraph - An (Part E: Explore Lineage, PR #37 and #52)

**Where the AI went wrong in Part E.**

| AI mistake | Who found it | How it was fixed |
|---|---|---|
| The first Build session for the domain code (PR #37) ran on Claude Opus 5.5, not the Build model Claude Sonnet 5.5 (AGENTS.md section 8). | An, before commit. | The code was discarded and rebuilt on Sonnet 5.5. Logged in `docs/AI_LOG.md` ("An (Part E) - Build"). |
| Panel E (PR #52) wrote `class E002 st_completed,sel`. In Mermaid the comma separates node ids, so selected and dimmed nodes lost their colors. `pytest` cannot see this. | An's review session, clicking through the panel in a headless browser. | One class per node (`st_<status>_sel`, `st_<status>_dim`), checked again in the browser. Logged in `docs/AI_LOG.md` ("An (panel E) - Build"). |
| Panel E status badges were all the default blue, and the graph was too small to read. | The same browser check. | Badge color set from the status, graph at full column width. |

**Decisions (An).** I chose the lineage order (nearest level first, each node once, stored order inside a level), the open-project error E2 with TC-E07, and that panel E reports a stale selection instead of clearing it (`docs/AI_LOG.md`, "Decisions on the open points").

**Verification.**
- **Tests:** TC-E01 to TC-E07 are in `tests/test_part_e.py`, and all 7 pass. The full suite gives 113 passed, which includes all 60 `test_tc_` rows of parts A to E.
- **Mutation checks:**
  - Removing the open-project check in `get_lineage` makes TC-E07 fail.
  - Removing the unknown-node check in `ancestors`/`descendants` makes TC-E04 and TC-E03 fail.
- **`tools/check_uml.py`:** "OK: classes and public methods match the UML". It lists no Part E helper.
- **`tools/check_ui.py`:** "OK: no rule found in src/ui".
- **Demo:** step 6 of `docs/DEMO_SCRIPT.md` was replayed on the real app and the lineage lists match.
