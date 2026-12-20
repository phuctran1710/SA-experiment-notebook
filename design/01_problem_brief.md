# 01 - Problem Brief
 Owner: Duy (team lead). First draft by Phuc.

 Interview Record:
- Stakeholder: the course instructor, acting as an AI researcher.
- Date: December 12th 2026. Length: 6 min 31 s (audio recording).
- Other input: points the instructor gave to the whole class (marked Class below).

## 1. Stakeholder and problem
- **Stakeholder:** an AI researcher who tunes models by changing hyperparameters and checking the results.
- **Problem:**
-  In a normal (linear) notebook you cannot see where an experiment came from. Branches (one baseline, many variations) and merges (two or more experiments combined) get lost.
-  Results get separated from the program that produced them
-  Experiments that are planned but not run yet are easy to forget.
- **Goal:** by looking at the graph, the researcher can see which experiments an experiment
  came from, and decide to keep going in the same direction or switch to a new one.

## 2. What we learned in the interview
| # | Finding | What it means for the design |
|---|---|---|
| F1 | The domain is AI. Experiments mostly change hyperparameters and look at the outcome. The researcher names the parameters (for example alpha, beta, gamma). | `parameters` is a dictionary; the researcher chooses the names. Demo data = ML training runs. |
| F2 | One project is one program or algorithm. There can be many projects. Each project is one tree map, projects never mix.| UC-01 Manage Projects. One project = one folder = one graph. |
| F3 | 	An experiment stores: title, date and time, the experimenter's name, input parameters, output results, metrics and notes. Notes may contain formulas written in LaTeX. The instructor also asked for an expected outcome (Class). | Fields `title`, `parameters`, `equation`, `expected_outcome`, `results`. `author`, `created_at`, `notes`. The form previews LaTeX. |
| F4 |An experiment can come from two or more earlier experiments; the researcher decides. It inherits their parameters, and these may clash. | A node can have several parents, so the graph is a DAG, not a tree. UC-03 Merge: every clash must be settled. |
| F5 | The researcher wants to keep records, see which experiment came after which, and see it as a picture. | Mermaid graph. UC-05 Explore Lineage. |
| F6 | Only one project is open at a time. Opening another project replaces it. | `NotebookService` holds exactly one open project. |
| F7 | A project is mostly one big tree, but it can also have extra trees or single nodes without parents. | Team decision AS-3: one baseline per project; extra trees go in separate projects. |
| F8 | Store the name of the code file, not the code itself, so each result stays attached to its program. | Field `code_file` (name only). Storing code is out of scope. |
| F9 | One user only . | No login, no roles, no editing by several people. |
## 3. Scope
**In scope:** create/open/switch projects, record and branch experiments, merge experiments,
run and record results, explore lineage, search and filter, save as `.md` files, NiceGUI interface with a mermaid graph. 

**Out of scope:** running the ML code itself (F8), several users editing at once, login and roles (F9), link between projects (F2), file attachments, cloud storage.

## 4. Assumptions and team decisions: 
The interview was short, so the team decided these points itself.

| ID | Assumption | Why |
|---|---|---|
| AS-1 | Status names are PLANNED, IN_PROGRESS, COMPLETED, ABANDONED. | Main handout text; we need at least 4 states. |
| AS-2 | ABANDONED is final. To try again, branch a new node. | History stays honest; fits "change direction". |
| AS-3 | A project has one baseline (root). It is empty until the first baseline is recorded, and every later experiment descends from it. An extra tree goes in its own project. | F2: one project is one tree map. One baseline keeps the lineage simple: every experiment traces back to the same start. F7 allows extra trees, so we ask the stakeholder to confirm (section 7). |
| AS-4 | When merging, the researcher picks one parent's value for each clashing parameter. A parameter with the same value in every parent, or given by only one parent, is inherited without asking. | F4 says values may clash but not how to settle them. Clear and testable. Part C decision. |
| AS-5 | Broken files and links to missing parents are skipped and reported. A broken file still reserves its node id (reserved_ids). A loop stops the opening. | Hand-edited files must not crash the app. A new node must never overwrite a file that can still be repaired. A loop breaks the DAG. |
| AS-6 | `project.yaml` holds project info only. It needs `schema_version` and `name`; other keys (such as `description`) are accepted and not checked. It never lists nodes or links; links come from `parent_ids` in node files. | One source of truth for links. Part A decision. |
| AS-7 | `author`, `code_file`, `equation` and `expected_outcome` may be empty.| F3 and F8 ask for them, but a planned experiment may not have a script or an expected result yet. |
| AS-8 | Search by status, parameter range, metric threshold and keyword in notes. Filters combine with AND, range limits are included, and the keyword ignores upper and lower case. | List from the handout. Part D decision. |
| AS-9 | Node ids look like `E001`, `E002`, ... and are unique inside a project. | Short, readable file names. |
| AS-10 | Every change is saved right away. There is no separate "Save all" step. | Switching projects (F6) can never lose work. Part A decision D4 |
| AS-11 | `results` holds numbers only (metric name -> value). Outputs that are not numbers go in the notes. | F3 name both "output result" and "metric". Number makes searches like "accuracy >= 0.9" possible.|
| AS-12 | Only COMPLETED experiments can be parents in a merge. The merged node starts as PLANNED. | A merge builds on finished results. Part C decision.|
| AS-13 | The main formula of an experiment can go in the optional `equation` field (LaTeX). Other formulas go in the notes. | F3: formulas are written in LaTeX. |

## 5. Domain rules (invariants)
1. Lifecycle: PLANNED -> IN_PROGRESS -> COMPLETED, and PLANNED or IN_PROGRESS -> ABANDONED. COMPLETED and ABANDONED are final.
2. A node becomes COMPLETED only if `results` has at least one metric. Completing sets `executed_at`; after that it never changes.
3. Parameters of a COMPLETED or ABANDONED node cannot change. Use `branch_child()` instead to create a new PLANNED child.
4. No loops: adding a link that makes a loop raises (`CycleDetectedError`)
5. A link connects only nodes of the open project. An unknown node id raises `NodeNotFoundError`.
6. A merge needs at least two different parents, all COMPLETED. Every clashing parameter gets one chosen value before the new node is created.
7. A project has at most one root (one baseline). Opening a project with more than one root is refused.

## 6. Saving rules
See `docs/FILE_FORMAT.md`. One folder per project, one `.md` file per experiment.
- One project = one folder with `project.yaml` and a `nodes/` folder.
- One experiment = one file `nodes/<node_id>.md`: YAML frontmatter for the fields, then Markdown notes.
- YAML is read and written with PyYAML, never with regular expressions.
- Only `parent_ids` is saved. `child_ids` is rebuilt every time the project opens.
- Safe write: write `<node_id>.md.tmp` first, then replace the old file in one step.
- Every file has `schema_version: 1`, and keys are always written in the same order.
- A broken file is skipped and reported, and its id stays reserved (AS-5).

## 7. Open questions

The stakeholder has not answered these yet. We use the answer on the right until they do.

| Question | Our answer for now |
|---|---|
| Is there a limit on the number of parents in a merge? | No limit; at least two (rule 6). |
| How are "output results" different from "metrics"? | AS-11. |
| Can a merge use parents that are not finished? | No (AS-12). |
| Should the experimenter's name be filled in automatically for each project? | No; the field is optional (AS-7). |
