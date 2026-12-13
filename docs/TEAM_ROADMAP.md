# Team Roadmap - Project B

## 1. Milestones
| Milestone | Deadline | Git checkpoint |
|---|---|---|
| M1 Requirements | Mon 14/12 | commit `M1: Problem brief, Use Cases, CRC` |
| M2 Design freeze | Wed 16/12 | tag `m2-design-freeze` |
| M3 Domain code and tests | Fri 18/12 | tag `m3-domain-verified` |
| M4 UI and demo prep | Sun 20/12 | tag `m4-final-submission` |
| Buffer | Mon 21/12 | fix only, no new features |
| **Demo** | **Tue 22/12** | |

A milestone starts only after the previous one is done.
The teacher checks this in Git: **no code before the tag `m2-design-freeze`.**

| Who | Part | Main job |
|---|---|---|
| Duy | Lead | Problem brief, merge use cases, Plan-mode audit, tags, reflection |
| Phuc | A | Projects + saving/loading, AGENTS.md, Git repo, runs OpenCode Build |
| Hoang | B | Record & branch, class diagram, shared names list |
| Anh | C | Merge experiments, CRC cards file |
| Trang | D | Run & results, search, state diagram, test plan |
| An | E | Lineage, sequence diagrams, app layout, demo script, sample data |

## 2. Rules for everyone
1. Work on your own branch (`part-b`, `part-c`, ...). Send work as a Pull Request. Check "Files changed" before merging. Merge only your own PR.
2. Use only the names in `design/04_class_diagram.puml`. Need a new name? Ask Hoang.
3. Log every AI use in `docs/AI_LOG.md`.
4. Use the Part A sections as the format example (use case, CRC table, UML, test table).
5. Post a short update on Line every evening: done / doing / blocked.
6. If you will be late, tell the group before the deadline.

---

## 3. M1 - Requirements (deadline Mon 14/12)
| Who | Task |
|---|---|
| Phuc | UC-01, CRC cards and test cases for Part A (done) |
| Hoang | UC-02 Record & Branch; CRC card `ExperimentNode` |
| Anh | UC-03 Merge; CRC card `ExperimentGraph`; merge all CRC cards into `03_crc_cards.md` |
| Trang | UC-04 Run & Record Results, UC-06 Search & Filter; CRC card `GraphSearchEngine` |
| An | UC-05 Explore Lineage; CRC for lineage methods |
| Duy | Finish `01_problem_brief.md`; merge all use cases into `02_use_cases.md`; commit M1 |

**Done when:** every use case has main, alternative and exception flows; every class has a CRC card.

## 4. M2 - Design freeze (deadline Wed 16/12)
| Who | Task |
|---|---|
| Everyone | Send your methods/exceptions to Hoang, a sequence diagram for your use case to An, your test cases to Trang |
| Hoang | Complete `04_class_diagram.puml` and the shared names list |
| Trang | Complete `05_state_diagram.puml` (guards on the arrows) and `07_test_plan.md` |
| An | Complete `06_sequence_diagrams.puml` |
| Duy, Phuc | Install OpenCode and log in with GitHub Copilot |
| Duy | Run OpenCode Plan mode to check that all design files agree; share the problems found |
| File owners | Fix the problems in their files |
| Everyone | Short meeting to confirm your part of the class diagram |
| Duy | Tag `m2-design-freeze` |

**Done when:** Plan mode finds no mismatch; every use case has classes, a sequence diagram and test rows.
**After the tag:** any change in `design/` needs its own commit `design: <reason>` and a line in `AI_LOG.md`.

## 5. M3 - Domain code and tests (deadline Fri 18/12)
| Who | Task |
|---|---|
| Phuc | Run OpenCode Build to generate `src/domain/` and `tests/`; open a PR |
| Everyone | Review your part in the PR: names match UML, rules present, a test for every TC row |
| Phuc | Fix the review comments |
| Guard owners | Mutation check: turn off your guard, run `pytest`, at least one test must fail |
| Duy | Tag `m3-domain-verified` when `pytest` passes 100% |

Mutation check owners:
| Guard | Owner |
|---|---|
| Loop check when opening a project | Phuc |
| Parameters locked after COMPLETED | Hoang |
| `CycleDetectedError` when adding a link; unresolved conflicts | Anh |
| COMPLETED needs at least one metric | Trang |

**Done when:** all tests pass; every guard breaks a test when removed; no class outside the UML.

## 6. M4 - UI and demo prep (deadline Sun 20/12)
| Who | Task |
|---|---|
| An | UI layout (which panel goes where) and the demo script `docs/DEMO_SCRIPT.md` |
| Phuc | Run OpenCode Build to generate `src/ui/app.py` from An's layout; fix bugs |
| Everyone | Test your own panel; report bugs |
| Everyone | Write one paragraph for the reflection: what changed in your design, what the AI did wrong, how you caught it |
| Everyone | Full demo rehearsal, including error cases |
| Duy | Merge the 2-page reflection; tag `m4-final-submission` |

Panels:
| Panel | Part |
|---|---|
| Choose / create / open project, load report | A |
| Experiment form with LaTeX preview, Branch button | B |
| Choose parents, parameter conflict table | C |
| Status buttons, results form, search bar and filters | D |
| Mermaid graph colored by status, ancestor highlight, app layout | E |

**Done when:** every use case and error case can be shown live; the UI never reads files or checks rules itself.

## 7. Demo day
Each member presents their own use case and can answer:
*where is the data, which class does this, what happens if it goes wrong.*

## 8. Optional extras (only if M3 is done early)
- Parameter diff: each node shows what changed from its parent (`lr: 0.01 -> 0.001`).
- Best path: highlight the branch with the best metric.
