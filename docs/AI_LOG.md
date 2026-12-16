# AI Usage Log

Write one entry for every AI session (OpenCode Plan/Build, Claude, Copilot).
This log shows we understand what the AI did. It is also the raw material for the 2-page reflection.

## Template
```
### YYYY-MM-DD - <member> - <tool and model> - <Plan / Build / Chat>
- Goal:
- Prompt (short):
- Files changed:
- How I checked it (tests run, diff read, compared with UML):
- Problems found and fixed (/undo used?):
- Design change needed? (if yes: commit "design: ..." with the reason)
```

## Entries

### 2026-12-13 - Phuc - Claude (chat assistant) - Chat
- Goal: Part A design files and the repository skeleton. No code.
- Prompt (short): "Plan and draft Part A (UC-01 Manage Projects, saving and loading). Explain every step."
- Files changed: AGENTS.md, README.md, design/01-07 (Part A sections), docs/*, sample_projects/.
- How I checked it: read every file; checked that class, method and exception names are the
  same in the class diagram, sequence diagrams, CRC cards and test plan. See docs/PART_A_EXPLAINED.md.
- Design change needed: no (before M2).
- Human check: previewed all .puml files in VS Code, no syntax errors.

### 2026-12-14 - An - Claude Code (Claude Opus 5.5) - Chat
- Goal: M1 for Part E: UC-05 Explore Lineage, CRC cards for the lineage methods, traceability row R10. No code.
- Prompt (short): "Finish all my tasks for the current phase, then show me before uploading."
- Files changed: design/02_use_cases.md (UC-05), design/03_crc_cards.md (Part E cards),
  docs/TRACEABILITY.md (R10), docs/AI_LOG.md.
- How I checked it: followed the UC-01 template; used only existing names (`NodeNotFoundError`,
  `parent_ids`, `child_ids`, `ExperimentGraph`, `NotebookService`); checked the flows against the
  sample project (E004 has two parents and a shared ancestor E001; E005 is a second root).
- Problems found and fixed: none yet. New names (`get_lineage`, `ancestors`, `descendants`, `Lineage`)
  are proposals and must be confirmed by Hoang before M2.
- Design change needed: no (before M2).
- ### 2026-12-16 - Hoang (Member B) - ChatGPT - Chat
- Goal: Prepare the design for UC-02 Record & Branch Experiment.
- Prompt (short): Align Member B's design with the team's Part A examples and shared conventions.
- Files changed: 02_use_cases.md, 03_crc_cards.md, 04_class_diagram.puml, 06_sequence_diagrams.puml, and 07_test_plan.md.
- How I checked it: Compared the draft with the supplied design files and reviewed the edits on part-b.
- Design change needed: Confirm the proposed method signatures and parameter-lock rules in the team review. OpenCode Plan Mode is pending.
