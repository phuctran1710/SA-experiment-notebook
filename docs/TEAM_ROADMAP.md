# Team Roadmap - Project B (finish Sun 20/12, demo Tue 22/12)

## 1. Big picture
```
M1 Requirements      M2 Design freeze      M3 Domain + tests     M4 UI + demo prep
Mon 14/12 23:00  ->  Wed 16/12 21:00   ->  Fri 18/12 21:00   ->  Sun 20/12 21:00  ->  Mon 21/12 buffer  ->  Tue 22/12 DEMO
(commit)             (tag)                 (tag)                 (tag)
```
You cannot start a milestone before the previous one is done.
The teacher checks this order in Git: **no code before the tag `m2-design-freeze`.**

| Who | Part | Main job |
|---|---|---|
| Duy | Lead | Problem brief, merge use cases, Plan-mode audit, tags, reflection |
| Phuc | A | Projects + saving/loading, AGENTS.md, Git repo, runs OpenCode Build |
| Hoang | B | Record & branch, class diagram, shared names list |
| Anh | C | Merge experiments, CRC cards file |
| Trang | D | Run & results, search, state diagram, test plan |
| An | E | Lineage, sequence diagrams, app layout, demo script, sample data |

## 2. Rules for everyone
1. Work on your own branch (`part-b`, `part-c`, ...). Send work as a Pull Request (PR). Look at "Files changed" before merging. Merge only your own PR.
2. Use only the names in `design/04_class_diagram.puml`. Need a new name? Ask Hoang first.
3. Every AI use goes into `docs/AI_LOG.md`.
4. Follow the Part A sections as the example for format (use case, CRC table, test table).
5. Daily check-in on Line at **21:00**: done / doing / blocked.
6. Late or blocked? Tell the group **before** the deadline, not after.

---

## 3. M1 - Requirements (deadline Mon 14/12 23:00)
**Goal:** everyone knows what their part must do and which class is responsible.

| Who | Task | File | Deadline |
|---|---|---|---|
| Phuc | UC-01, CRC cards, test cases for Part A | 02, 03, 07 | Done |
| Hoang | UC-02 Record & Branch. Form fields: title, author, code_file, equation, expected_outcome, parameters, notes (LaTeX). Branch from one parent. CRC card `ExperimentNode` | 02, 03 | Mon 20:00 |
| Anh | UC-03 Merge (several parents, inherit parameters, user picks one value per conflict, no link outside the project). CRC card `ExperimentGraph` | 02, 03 | Mon 20:00 |
| Trang | UC-04 Run & Record Results (start, record metrics, complete, abandon) and UC-06 Search & Filter (status, parameter range, metric threshold, keyword). CRC card `GraphSearchEngine` | 02, 03 | Mon 20:00 |
| An | UC-05 Explore Lineage (several roots, click a node to highlight ancestors and show details). CRC for lineage methods | 02, 03 | Mon 20:00 |
| Anh | Merge all CRC cards into one consistent file | 03 | Mon 22:00 |
| Duy | Finish problem brief; merge all use cases; commit `M1: Problem brief, Use Cases, CRC` | 01, 02 | Mon 23:00 |

**Done when:** 6 use cases exist, each with main, alternative and exception flows; every class has a CRC card; the M1 commit is on `main`.

---

## 4. M2 - Design freeze (deadline Wed 16/12 21:00)
**Goal:** all UML and the test plan are complete and agree with each other. Then the design is locked.

### Tue 15/12 - each member sends their pieces (deadline 20:00)
| Who | Sends to | What |
|---|---|---|
| Phuc | - | Part A UML already in 04 and 06 |
| Anh | Hoang | Merge methods and exceptions for the class diagram |
| Trang | Hoang | `GraphSearchEngine` methods; status-change methods |
| An | Hoang | Lineage methods (`ancestors`) |
| Hoang, Anh, Trang | An | One sequence diagram for your main use case (copy the style of SD-01b) |
| Hoang, Anh, An | Trang | Test cases for your part (TC-B.., TC-C.., TC-E..) |

### Tue 15/12 - owners merge (deadline 23:00)
| Who | File | Must contain |
|---|---|---|
| Hoang | `04_class_diagram.puml` + shared names list | Every class, method, exception from all parts |
| Trang | `05_state_diagram.puml` | PLANNED -> IN_PROGRESS -> COMPLETED / ABANDONED, every guard written on its arrow |
| Trang | `07_test_plan.md` | One row per rule and exception flow, for all parts |
| An | `06_sequence_diagrams.puml` | At least one diagram per use case |

### Wed 16/12 - audit and freeze
| Time | Who | Task |
|---|---|---|
| before 12:00 | Duy, Phuc | Install OpenCode, log in with GitHub Copilot (Student Pack) |
| 12:00 | Duy | Run OpenCode **Plan mode** (GPT or Gemini model): check that 02-07 and AGENTS.md agree. Post the list of problems on Line |
| 12:00-18:00 | File owners | Fix the problems in their files |
| 19:00 | All (Google Meet, 30 min) | Quick walk-through of the class diagram; everyone confirms their part |
| 21:00 | Duy | Tag `m2-design-freeze`, log the audit in AI_LOG |

**Done when:** Plan mode finds no mismatch; every use case has classes, a sequence diagram and test rows; tag pushed.
**After this tag:** any change in `design/` needs its own commit `design: <reason>` and an AI_LOG line (it goes in the reflection).

---

## 5. M3 - Domain code and tests (deadline Fri 18/12 21:00)
**Goal:** the business rules and saving/loading work, and pytest proves every rule.

| Day / time | Who | Task |
|---|---|---|
| Thu 17/12 morning | Phuc | Run OpenCode **Build** (Claude Sonnet) on branch `build-domain`: generate `src/domain/` and `tests/` from the design. Run `pytest`. Open a PR. Post on Line |
| Thu 17/12 by 22:00 | Each member | Review your own part in the PR: names match UML? rules present? tests for every TC row? Write comments on the PR |
| Fri 18/12 by 15:00 | Phuc | Fix the comments (with OpenCode or by hand), log every session |
| Fri 18/12 by 18:00 | Each guard owner | **Mutation check:** comment out your guard, run `pytest`, a test must fail, then restore |
| Fri 18/12 21:00 | Duy | Merge PR, tag `m3-domain-verified` |

Mutation check owners:
| Guard | Owner |
|---|---|
| Loop check on load (TC-A09) | Phuc |
| Parameters locked after COMPLETED | Hoang |
| `CycleDetectedError` when adding a link; unresolved conflicts | Anh |
| COMPLETED needs at least one metric | Trang |

**Done when:** `pytest` passes 100%; each guard fails at least one test when removed; no class outside the UML.

---

## 6. M4 - UI and demo prep (deadline Sun 20/12 21:00)
**Goal:** a NiceGUI app that shows every use case and every error, with zero business logic in the UI.

| Day / time | Who | Task |
|---|---|---|
| Fri 18/12 by 22:00 | An | Write the UI layout spec (which panel where) and a draft demo script in `docs/DEMO_SCRIPT.md` |
| Sat 19/12 morning | Phuc | Run OpenCode Build stage 2 on branch `build-ui`: `src/ui/app.py` from An's layout. Open a PR |
| Sat 19/12 by 20:00 | Each member | Test your own panel in the app; report bugs on the PR |
| Sat 19/12 by 23:00 | Phuc | Fix bugs; Duy merges |
| Sun 20/12 by 12:00 | Each member | Write one paragraph for the reflection: what changed in your design and why, what the AI did wrong and how you caught it |
| Sun 20/12 14:00 | All (Google Meet) | Full demo rehearsal with An's script, including the error cases |
| Sun 20/12 21:00 | Duy | Merge the 2-page reflection, tag `m4-final-submission` |

Panels:
| Panel | Part |
|---|---|
| Choose / create / open project, load report | A |
| Experiment form with LaTeX preview, Branch button | B |
| Choose parents, parameter conflict table | C |
| Status buttons, results form, search bar and filters | D |
| Mermaid graph colored by status, ancestor highlight, app layout | E |

**Done when:** every use case and exception flow can be shown live; the UI never reads files or checks rules itself.

---

## 7. Buffer and demo
- **Mon 21/12:** fix only what broke in the rehearsal. No new features.
- **Tue 22/12:** demo. Each member presents their own use case and can answer: *where is the data, which class does this, what happens if it goes wrong.*

## 8. Optional extras (only if M3 is done early)
- Parameter diff: each node shows what changed from its parent (`lr: 0.01 -> 0.001`).
- Best path: highlight the branch with the best metric.
