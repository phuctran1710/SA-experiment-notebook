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
