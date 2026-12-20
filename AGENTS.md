# AGENTS.md - Rules for AI coding agents

Any AI agent (OpenCode Plan or Build) working in this repo must read this file first.
If a request breaks a rule here, stop and ask the human.

## 1. What we are building
A notebook for AI/ML experiments. Experiments form a graph (a DAG): one experiment can
branch into many, and two experiments can be merged into one. Each experiment is saved
as one Markdown file with YAML frontmatter.

The design in `design/` is the source of truth. Code follows the design, not the other way.

## 2. Fixed technology
- Python 3.11+.
- Libraries: `pyyaml`, `pytest`, `nicegui`. Nothing else unless the team agrees and writes it in `docs/AI_LOG.md`.
- Read YAML with `yaml.safe_load`. Write YAML with `yaml.safe_dump(sort_keys=False, allow_unicode=True)`.
- Never parse YAML with regular expressions.
- Draw the graph with NiceGUI `ui.mermaid`. Do not build your own drawing canvas.

## 3. Layers (strict)
```
src/ui/app.py  ->  NotebookService  ->  domain classes (graph, node)  and  NodeStorageRepository  ->  .md files
```
- `src/domain/` never imports `nicegui` or anything from `src/ui/`.
- `src/ui/` has no business rules. It does not check status, does not check cycles,
  does not read or write files, and does not change entity fields directly.
  It only calls `NotebookService` and shows results or error messages.
- Only `NodeStorageRepository` reads or writes files.

## 4. Follow the design exactly
- Use the class names, method names, parameters and exceptions from `design/04_class_diagram.puml`.
- Do not add public classes or public methods that are not in the diagram.
  Small private helpers (names starting with `_`) are allowed.
- Every public domain method has a docstring that names its use case, for example
  `"""UC-01: Open an existing project."""`
- If the design looks wrong, stop and explain. Do not quietly do something different.
- After the tag `m2-design-freeze`, every change in `design/` needs its own commit
  (`design: <reason>`) and a line in `docs/AI_LOG.md`.

## 5. Domain rules (must be in `src/domain/` and must be tested)
1. Status values: `PLANNED`, `IN_PROGRESS`, `COMPLETED`, `ABANDONED`.
   `COMPLETED` and `ABANDONED` are final (no way out).
2. A node can become `COMPLETED` only if `results` has at least one metric.
3. Parameters of a `COMPLETED` or `ABANDONED` node cannot change. To try new values, call
   `branch_child(...)`, which creates a new `PLANNED` child.
4. Adding a parent-child link that makes a loop raises `CycleDetectedError`.
5. A link can only connect two nodes of the currently open project.
   An unknown node id raises `NodeNotFoundError`.
6. A merge needs at least two different `COMPLETED` parents. Every conflicting parameter must get one chosen value
   before the new node is created.
7. A project has at most one root (one baseline). Opening a project with more than one root is refused.
8. Only `parent_ids` is saved in files. `child_ids` is always rebuilt when loading.

## 6. Saving and loading (details in `docs/FILE_FORMAT.md`)
- One project = one folder with `project.yaml` and `nodes/<node_id>.md`.
- Save safely: write a temporary file in the same folder, then `os.replace` it.
- Frontmatter keys are always written in the same order. Every file has `schema_version: 1`.
- When opening a project:
  - a broken file is skipped and listed in a `LoadReport`;
  - a link to a missing parent is removed and listed in the `LoadReport`;
  - a loop stops the opening with `CycleDetectedError`, and the old project stays open.

## 7. Tests
- Every row `TC-xx` in `design/07_test_plan.md` has a test named `test_tc_xx_<short_name>`.
- Tests run offline and only write inside pytest's `tmp_path`.
- Each rule in section 5 has at least one test that fails if the rule is removed (mutation check).
- Run `pytest -q` before every commit. Never commit failing tests.

## 8. How AI is used in each phase
- Phase 2: PLAN mode only (read-only). Check that all design files agree with each other and with this file.
- Phase 3: BUILD stage 1. Create `src/domain/` and `tests/` only.
- Phase 4: BUILD stage 2. Create `src/ui/app.py` only.
- Build model: Claude Sonnet 5.5 (Anthropic API, or GitHub Copilot). Plan (audit) model: a different
  family (GPT or Gemini), so the check is independent. The Plan audit before `m2-design-freeze` used GPT-6.2 Sol Pro.
- A Build session must use the Build model. If the active model is not Claude, stop and switch (`/models`) before building.
- Write every AI session in `docs/AI_LOG.md`.

## 9. Git
- One branch per part: `part-a` to `part-e`. Merge into `main` only through a Pull Request.
- Only the team lead (Duy) or Part A (Phuc) creates tags: `m2-design-freeze`, `m3-domain-verified`, `m4-final-submission`.
- Commit message format: `<area>: <what>`, for example `design: add UC-01`.

## 10. Working with the human (a gentle reminder)
Each member owns one part and must be able to explain it to the teacher.
So please work as a helper, not on autopilot:
- Before a design task (use case, CRC, diagram, test rows), explain in simple words what it is and why we need it.
- Ask the human about the choices that are theirs: business rules, what the user sees, new names or methods, and anything that touches the file format or the statuses. Give two or three options and say which one you suggest. Then wait for the answer.
- You may do the routine work without asking: formatting, PlantUML syntax, checking that names match, and code or tests that follow decisions already made.
- Mark decisions the human made as `Decision: <name>`. If the human says "you decide", give one reason and ask them to confirm.
- Edit only the files of the human's own part (see `docs/TEAM_ROADMAP.md`).
- Afterwards, list what you did and what to double-check, and add a line to `docs/AI_LOG.md`.
