# Part A Explained (for Phuc)

This file explains what was done for Part A, in what order, and why.
Read it from top to bottom once. Then use section 6 to practice for the demo.

---

## 1. What Part A is
Part A = **UC-01 Manage Projects** + **saving and loading data** + **team setup** (repo, AGENTS.md).

- **Project:** one research topic, for example "image classification". It is one folder on disk.
- **Experiment (node):** one training run, for example "CNN with lr = 0.001". It is one `.md` file.
- **Graph:** the arrows between experiments ("E2 came from E1"). It is rebuilt from the files every time a project is opened.

Every other part needs Part A. Without saving and loading, nothing survives a restart,
and the demo cannot even open a project.

---

## 2. The four basic ideas (your answers to questions 16-19)

### 2.1 Where is the data? (question 16)
- While the app runs: in memory, inside Python objects (`ExperimentGraph` holds `ExperimentNode`s).
- After every change: on disk, in `<project>/nodes/E001.md`, `E002.md`, ...
- The files are the real data. Memory is only a working copy.

The path of one "Save" click:
```
button in app.py -> NotebookService -> domain rules -> NodeStorageRepository -> E004.md
```
Picture and details: `docs/DATA_FLOW.md`.

### 2.2 Why the UI must not touch files or rules (question 17)
Think of a restaurant: the waiter (UI) takes the order and brings the food.
The waiter does not cook (rules) and does not go into the storeroom (files).
- If rules were inside buttons, a second button could forget them. Tests could not catch it.
- If the UI wrote files, there would be two places that write files, and they could disagree.
- The teacher gives 20 points for "zero business logic in the UI".

### 2.3 What NiceGUI is (question 18)
NiceGUI is a Python library that makes a web page from Python code. No HTML/JavaScript needed.
```python
from nicegui import ui
ui.label("Hello")
ui.button("Click me", on_click=lambda: ui.notify("Clicked"))
ui.run()
```
Running this opens a page in the browser. `ui.mermaid(...)` draws a graph from text.
You will try it in Phase 4. You do not need it today.

### 2.4 YAML frontmatter and rebuilding the graph (question 19)
A node file has two parts:
```markdown
---
node_id: E004            <- YAML: data the program reads
parent_ids: [E002, E003]
parameters: {lr: 0.001}
---
Free notes here.          <- Markdown: text for humans
```
Only `parent_ids` ("who are my parents") is saved. When a project opens:
1. Read all files -> list of nodes.
2. For each node, for each parent id: add this node to that parent's `child_ids`.
3. Nodes with no parents are the **roots**.
4. Check there is no loop (A -> B -> A).

We save only one direction because saving both could disagree after a hand edit.

---

## 3. What was done, in order, and why

| # | Step | File(s) | Why this step, why in this order |
|---|---|---|---|
| 1 | Read the handout, the interview summary and the team assignment | (input) | You cannot design before you know what the stakeholder wants |
| 2 | Made the missing decisions (Assumptions AS-1 to AS-10) | `design/01_problem_brief.md` | The interview was short. Written assumptions are valid and easy to defend. Everyone else depends on them |
| 3 | Wrote the rules for the AI and the team | `AGENTS.md` | OpenCode reads this before writing code. It keeps the AI inside the design (rubric category 2) |
| 4 | Wrote UC-01 with exception flows | `design/02_use_cases.md` | The use case says *what* the system does. Exception flows = what can go wrong; each one becomes a test |
| 5 | Wrote CRC cards | `design/03_crc_cards.md` | Decides *which class is responsible* for each job before drawing UML |
| 6 | Drew the class diagram (Part A classes) | `design/04_class_diagram.puml` | Turns the CRC cards into exact names and methods. This is the contract for the code |
| 7 | Drew three sequence diagrams | `design/06_sequence_diagrams.puml` | Shows the order of calls for create, open and save. Proves the classes can really do the use case |
| 8 | Wrote 13 test cases | `design/07_test_plan.md` | Each exception flow and rule gets a test. TC-A09 is the one that fails in the mutation check |
| 9 | Defined the file format and made sample data | `docs/FILE_FORMAT.md`, `sample_projects/` | Answers "where is the data and what does it look like". The sample is also the demo data |
| 10 | Wrote the data flow, traceability and AI log | `docs/DATA_FLOW.md`, `TRACEABILITY.md`, `AI_LOG.md` | Directly answers the teacher's criticism from the last assignment |
| 11 | Wrote the team roadmap and GitHub guide | `docs/TEAM_ROADMAP.md`, `GITHUB_SETUP.md` | The team did not know what to do or in which order |

Steps 2 to 8 follow the course method: **requirements -> responsibilities -> structure -> behaviour -> tests**.

---

## 4. The Part A classes in one sentence each
| Class | One sentence |
|---|---|
| `NotebookService` | The front door: the UI talks only to it, and it keeps the one open project |
| `NodeStorageRepository` | The storeroom keeper: the only class that reads and writes files |
| `LoadReport` | A receipt after opening: what loaded, what was skipped and why |
| `ExperimentGraph` | The map of experiments: builds links, finds roots, refuses loops |
| `ExperimentNode` | One experiment and its data |

---

## 5. Key design choices and why
| Choice | Why |
|---|---|
| One folder per project, one file per experiment | Matches the handout; easy to read; Git shows changes per experiment |
| Several roots allowed | A new model family is a new starting point; fewer special rules |
| Broken file -> skip and report; loop -> refuse to open | A hand edit should not kill the whole project, but a loop breaks the graph |
| Safe write (write `.tmp`, then rename) | A crash in the middle of saving never leaves a half-written file |
| Fixed key order + `schema_version` | Clean Git diffs; old files still readable if the format changes |
| Save after every change | Switching projects never loses work, so no "unsaved changes" dialog is needed |

---

## 6. Questions the teacher may ask (practice)
1. **Where is the data stored?** In one `.md` file per experiment, inside the project folder. Memory is only a copy.
2. **What happens if I delete a parent file by hand?** The child still loads, the broken link is removed and shown in the load report (TC-A08).
3. **What if someone edits files to make a loop?** Opening fails with `CycleDetectedError` and the old project stays open (TC-A09).
4. **Why don't you save `child_ids`?** Saving both directions could disagree. We rebuild children from parents (TC-A05).
5. **Why can the UI not save files?** Only the repository writes files, so the rules cannot be skipped. The UI only calls `NotebookService`.
6. **How do you know the AI followed your design?** AGENTS.md forbids unmodeled classes; we compare code with the class diagram and log every AI session in `docs/AI_LOG.md`.
7. **Which guard will you turn off for the mutation check?** The loop check on load; TC-A09 then fails.

---

## 7. What Part A does next
| When | What |
|---|---|
| Today | Push the repo (`docs/GITHUB_SETUP.md`), invite the team, send `docs/TEAM_ROADMAP.md` on Line |
| 14-15/12 | Answer questions from the team; check their names match the class diagram |
| 16/12 | Help Duy with the Plan mode check |
| 17-18/12 | Run OpenCode Build for `src/domain/` and `tests/`; make TC-A01 to A13 pass; log in AI_LOG |
| 19/12 | Build the project panel (New / Open project, show load report) |
| 20/12 | Demo part: open the sample project, close, reopen -> same graph; show a broken file being reported |
