# Plan for the shared core (Phuc, Stage 2, Step 6)

Run this only after the tag `m2-design-freeze` exists. No code in `src/` before that.

## Goal
Give every member a working base, so all five parts can build in parallel on the same files.

## Idea: classes with stubs
Some classes are used by several parts. For example `ExperimentNode` has methods from Part B (`branch_child`, `update_parameters`)
and Part D (`start`, `record_metric`, `complete`, `abandon`). One class cannot live in five files.
So the core creates **every class and every public method in `design/04_class_diagram.puml`**.
- Methods that belong to Part A and the plain data fields are fully implemented.
- Every other method is a stub: correct name and parameters, a docstring with its use case, and `raise NotImplementedError`.
- Each stub has a comment `# Part B`, `# Part C`, `# Part D` or `# Part E` above it.
- Each member later replaces only the stubs with their own letter. This keeps the code 1-to-1 with the UML.

## Decision: `next_node_id` is built in the core (Phuc)
`design/parts/part_a.md` lists `ExperimentGraph.next_node_id()` under Part B, but TC-A14 (Part A) needs it to skip used and reserved IDs.
So the core implements it fully. Part B uses it and tests its own rules (TC-B*). Design files stay unchanged, so `design/` has no diff after the tag.

## What the core contains
| File | Content |
|---|---|
| `src/domain/errors.py` | all exceptions from 04 |
| `src/domain/models.py` | `NodeStatus`, `ExperimentNode` (fields, stubs for B and D methods) |
| `src/domain/load_report.py` | `LoadReport` (with `reserved_ids`) |
| `src/domain/graph.py` | `ExperimentGraph` (Part A methods done; the rest stubs) |
| `src/domain/repository.py` | `NodeStorageRepository` (Part A, complete) |
| `src/domain/service.py` | `NotebookService` (create, open, current graph done; the rest stubs) |
| `src/domain/search.py` | `GraphSearchEngine` (stub) |
| `tests/test_part_a.py` | tests TC-A01 to TC-A14 |

## Prompt for OpenCode (BUILD mode)
```text
Read AGENTS.md, design/01_problem_brief.md, design/04_class_diagram.puml, docs/FILE_FORMAT.md and design/parts/part_a.md.
Create the shared core in src/domain/ exactly as design/04_class_diagram.puml says (same class names, method names, parameters).
- Implement fully: NodeStatus, ExperimentNode fields, LoadReport (including reserved_ids), NodeStorageRepository, the Part A methods of ExperimentGraph and NotebookService, and ExperimentGraph.next_node_id (needed by TC-A14; it must skip loaded ids and reserved_ids).
- Every other public method: a stub with the signature from 04, a docstring naming its use case, and `raise NotImplementedError`.
  Put a comment "# Part X" above each stub, where X is the part letter in the design.
- Create tests/test_part_a.py with one test per row TC-A01 to TC-A14, named test_tc_axx_<short_name>, using tmp_path.
- Do not add classes or public methods that are not in 04. Do not touch design/ or src/ui/.
- Run pytest -q. Stub tests are not expected yet. Report anything in the design that looks wrong instead of changing it.
```

## Checks after the build (Phuc)
1. Every class and method in 04 exists in the code, nothing extra (compare line by line).
2. `pytest -q` passes for Part A.
3. Mutation check: turn off the loop check in `ExperimentGraph.from_nodes`, TC-A09 must fail. Put it back.
4. Add a line to `docs/AI_LOG.md`: what the AI did, what you decided, what you changed.
5. Open a Pull Request, merge it, then post on Line: "Core is on main, pull now."

## Decision: stubs inside the shared class files (Phuc, with Anh's agreement as the second decider)
We do **not** use a separate code file per part. Reasons:
- The handout grades UML-to-code fidelity: one class in the UML must be one class in the code. `ExperimentNode` has methods from Parts B and D, so it cannot be split.
- Each member still works alone: they replace only the stubs marked with their letter and write only their own test file (`tests/test_part_x.py`).

Rules to avoid Git conflicts:
1. In each class, order the methods by part letter (A, then B, C, D, E) with one blank line between methods.
2. Edit only your own stubs. Never reformat or reorder a method that is not yours.
3. Pull `main` before you start and again before you open your PR. Keep each PR small (your methods and your test file).
4. If Git shows a conflict in a method that is not yours, keep the other person's version and tell Phuc.
5. Duy does not need to "connect modules": everything is already connected through the shared classes. Duy runs all tests after the PRs are merged and tags `m3-domain-verified`.
