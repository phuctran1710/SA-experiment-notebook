# Experiment Notebook (Final Capstone - Option B)

A notebook for AI/ML experiments, organized as a graph. One baseline can branch into
many variations, and two experiments can be merged into one. Every experiment is a
plain Markdown file you can open in any editor.

**Team:** Duy (lead), Phuc (A), Hoang (B), Anh (C), Trang (D), An (E)
**Course:** System Analysis, NTUST. **Demo:** 22/12/2026.

## Start here
1. `docs/TEAM_ROADMAP.md` - who does what, and when.
2. `AGENTS.md` - the rules for us and for the AI.
3. `design/01_problem_brief.md` - the problem and the decisions we made (Assumptions).
4. `docs/DATA_FLOW.md` - how the parts fit together and where the data lives.

## Folders
| Folder | What is inside |
|---|---|
| `design/` | Problem brief, use cases, CRC cards, UML (PlantUML), test plan |
| `docs/` | File format, data flow, traceability, AI log, roadmap, guides |
| `src/domain/` | Business rules and saving/loading (Phase 3) |
| `src/ui/` | NiceGUI app (Phase 4) |
| `tests/` | pytest tests (Phase 3) |
| `sample_projects/` | Example project used in the demo |

## Run (from Phase 3)

For the reviewable website on `part-c`, follow [the preview run guide](https://github.com/phuctran1710/SA-experiment-notebook/blob/part-c/PREVIEW.md)
and use the [manual checklist](docs/CHECKLIST_TEST_THU_CONG_EXPERIMENT_NOTEBOOK.xlsx).

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
python src/ui/app.py
```

## Milestones
| Tag | Meaning |
|---|---|
| M1 commit | Problem brief, use cases, CRC cards |
| `m2-design-freeze` | All UML and the test plan are done and locked |
| `m3-domain-verified` | Domain code and tests pass |
| `m4-final-submission` | UI, demo, reflection |

## Roadmap
PHASE 1: REQUIREMENTS (Dec 14)          → Milestone M1 (commit)
  Everyone writes their assigned use cases + CRC cards
  Anh merges CRC cards; Duy merges use cases + problem brief → commit M1
        │
        ▼
PHASE 2: UML DESIGN (Dec 16)            → Milestone M2 (tag m2-design-freeze)
  Everyone sends: methods → Hoang, sequences → An, test cases → Trang
  Hoang: class diagram | Trang: state diagram + test plan | An: sequence diagrams
  Duy runs OpenCode Plan mode to review → fixes discrepancies → tags M2 (design freeze)
        │
        ▼
PHASE 3: DOMAIN CODE + TESTS (Dec 18)   → Milestone M3 (tag m3-domain-verified)
  Phuc runs OpenCode Build to generate code + tests
  Everyone reviews their own code + mutation-checks their own guards
  100% pytest pass → Duy tags M3
        │
        ▼
PHASE 4: UI + DEMO (Dec 20)             → Milestone M4 (tag m4-final-submission)
  An: UI layout + demo script | Phuc runs OpenCode to generate app.py
  Everyone tests their own panel + writes 1 reflection paragraph
  Demo rehearsal → Duy compiles 2-page reflection → tags M4
        │
        ▼
Dec 21–22: Backup / Contingency days

Details: docs/TEAM_ROADMAP.md
