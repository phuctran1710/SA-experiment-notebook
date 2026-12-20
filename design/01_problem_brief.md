# 01 - Problem Brief

Draft by Part A (Phuc). The team lead (Duy) finalizes it.

## 1. Stakeholder and problem
- **Stakeholder:** an AI researcher who tunes models by changing hyperparameters and checking the results.
- **Problem:** in a normal (linear) notebook you cannot see where an experiment came from.
  Branches (one baseline, many variations) and merges (two experiments combined) get lost.
  Experiments that are planned but not run yet are easy to forget.
- **Goal:** by looking at the graph, the researcher can see which experiments an experiment
  came from, and decide to keep going in the same direction or switch to a new one.

## 2. What we learned in the interview
| # | Finding | What it means for the design |
|---|---|---|
| F1 | The domain is AI. Experiments mostly change hyperparameters and look at the outcome. | Parameters and results are mostly numbers. Demo data = ML training runs. |
| F2 | There can be many projects. Each project is one tree map. | UC-01 Manage Projects. One project = one folder = one graph. |
| F3 | An experiment stores: title, which parameters change, which equation it uses, expected outcome, result. | Fields `title`, `parameters`, `equation`, `expected_outcome`, `results`. |
| F4 | Two earlier experiments can be mixed into a next-layer experiment. | A node can have several parents, so the graph is a DAG, not a tree. |
| F5 | The user must see the lineage to decide the next direction. | UC-05 Explore Lineage (parameter diff and best path are optional extras). |

## 3. Scope
**In scope:** create/open/switch projects, record and branch experiments, merge experiments,
run and record results, explore lineage, search and filter, save as `.md` files, NiceGUI interface.

**Out of scope:** running the ML code itself, several users editing at once, login,
file attachments, cloud storage.

## 4. Assumptions
The interview was short, so the team decided these points itself.

| ID | Assumption | Why |
|---|---|---|
| AS-1 | Status names are PLANNED, IN_PROGRESS, COMPLETED, ABANDONED. | Main handout text; we need at least 4 states. |
| AS-2 | ABANDONED is final. To try again, branch a new node. | History stays honest; fits "change direction". |
| AS-3 | A project is empty until its first baseline. Every later experiment descends from that single baseline. | Independent baselines belong in separate projects. A merge can still have several parents in the same DAG. |
| AS-4 | When merging, the user picks one value for each conflicting parameter. | Clear and testable rule. |
| AS-5 | Broken files and links to missing parents are skipped and reported. A loop stops the opening. | Hand-edited files must not crash the app. A loop breaks the DAG. |
| AS-6 | `project.yaml` holds project info only. Links come from `parent_ids` in node files. | One source of truth for links. |
| AS-7 | Extra optional fields: `author` and `code_file`. | Shows who ran it and which script, so it can be repeated. |
| AS-8 | Search by status, parameter range, result threshold, and keyword in notes. | List from the handout. |
| AS-9 | Node ids look like `E001`, `E002`, ... and are unique inside a project. | Short, readable file names. |
| AS-10 | Every change is saved right away. There is no separate "Save all" step. | Switching projects can never lose work. |

## 5. Domain rules (invariants)
1. COMPLETED needs at least one metric in `results`.
2. COMPLETED and ABANDONED are final.
3. Parameters of a COMPLETED node cannot change. Use `branch_child()` instead.
4. No loops (`CycleDetectedError`). Links only inside the open project (`NodeNotFoundError`).
5. Merge conflicts must be resolved before the merged node is created.

## 6. Saving rules
See `docs/FILE_FORMAT.md`. One folder per project, one `.md` file per experiment,
YAML frontmatter plus Markdown notes, safe writes, fixed key order, `schema_version`.
