# Final checklist (what the teacher can check, and how we check it first)

Run these from the repo root before tag `m4-final-submission`. Phuc owns this list.

| # | Teacher check | Our check | Done when |
|---|---|---|---|
| 1 | Tags exist: `m2-design-freeze`, `m3-domain-verified`, `m4-final-submission` | `git tag` | all three listed, and pushed (`git ls-remote --tags origin`) |
| 2 | M1 commit message | `git log --oneline` | a commit "M1: Problem brief, Use Cases, CRC" exists |
| 3 | Design changes after the freeze are explained | `git diff m2-design-freeze m3-domain-verified -- design/` | the only difference is wording in `design/01_problem_brief.md`, explained in `docs/AI_LOG.md` |
| 4 | UML matches the code | `python tools/check_uml.py` | prints "OK" |
| 5 | Every test case has a test | `pytest -q` | all pass (113 at m3) and each `TC-xx` row has a test `test_tc_xx_...` |
| 6 | Turn off a guard, a test fails (mutation) | see the table below | each guard breaks at least one test; put the code back |
| 7 | UI has no business rules | `python tools/check_ui.py` | prints "OK" |
| 8 | UI only calls `NotebookService` | read `src/ui/*.py` imports | no repository or graph import |
| 9 | Persistence: restart keeps the data | open a sample project, record an experiment, close the app, open again | the experiment is still there |
| 10 | AI log is complete | read `docs/AI_LOG.md` | one entry per AI session: tool, model, what the AI did, what we decided |
| 11 | Plan audit and Build use different model families | `docs/AI_LOG.md` | audit GPT-6.2 Sol Pro; core and Part B built with Claude Sonnet 5.5; others: model written in their entry |
| 12 | Demo runs the script | `python -m src.ui.app` and `docs/DEMO_SCRIPT.md` | every step works, including one error case per person |
| 13 | 2-page reflection | `docs/REFLECTION.md` | every member has a paragraph; two pages |
| 14 | Interview evidence | Duy's evidence file | 20 minutes (we have 6 min 31 s: record more or explain) |

## Mutation checks (turn the guard off, run `pytest -q`, a test must fail, put it back)
| Guard | Where | Test that must fail |
|---|---|---|
| Loop check when opening a project | `ExperimentGraph.from_nodes` calls `_check_no_cycle` | TC-A09 |
| One root per project | `ExperimentGraph.from_nodes` (`MultipleRootsError`) | TC-A06 |
| Parameters locked after COMPLETED or ABANDONED | `ExperimentNode.update_parameters` | TC-B03, TC-B10 |
| Loop check when adding a link | `ExperimentGraph.add_edge` | TC-C09 |
| Unresolved merge conflict | `ExperimentGraph.resolve_merge_parameters` | TC-C08 |
| COMPLETED needs one metric | `ExperimentNode.complete` | TC-D04 |
| No open project for lineage | `NotebookService.get_lineage` | TC-E07 |

## Every member can explain, for their own part
- where each method is in the UML and which use case it serves;
- which rule it enforces and which test fails when the rule is removed;
- what the AI wrote and what you decided or fixed yourself.
