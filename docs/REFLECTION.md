# Architectural reflection - Graph-Based Experimenters' Notebook (Project B)

Team: Duy (lead), Phuc (Part A, Part B for Hoang), Hoang (Part B), Anh (Part C), Trang (Part D), An (Part E).
Individual paragraphs are in `docs/reflection/`. Every claim names a commit, PR or file.

## 1. Process and checkpoints
- `M1: Problem brief, Use Cases, CRC` (`c8904b0`, 20/12 18:02); Plan-audit fixes (PR #24) and tag `m2-design-freeze` (`b89937c`, 18:35).
- Core (PR #30) and the domain code of parts B to E (PR #34, #36, #37, #43); tag `m3-domain-verified` (`5acf779`, 19:44).
- Panels A and B (PR #38, #40) before m3; panels C, D, E (PR #46, #53, #52) and `src/ui/app.py` (PR #47) after; demo fixes PR #59;
  tag `m4-final-submission` on the final commit, which includes this report.

## 2. From interview to design
One 6 min 31 s interview with the instructor acting as an AI researcher (12/12), plus points given in class (`docs/INTERVIEW.md`).
The handout asks for 20 minutes; open points became AS-1 to AS-13 and the open questions of file 01.
Nine findings became six use cases. Example: F4 "can one experiment come from two different experiments? ... they may be clashed"
-> AS-4 (the researcher picks one parent's value per clash) -> UC-03 -> `UnresolvedMergeConflictError` -> TC-C08.
We chose differently from the stakeholder twice: one baseline per project (AS-3, although F7 allows extra trees) and
merges of COMPLETED experiments only (AS-12).

## 3. What the Plan-mode audit caught
A read-only audit with GPT-6.2 Sol Pro, a different family from the Claude build model, checked all design files (PR #24, `d6028fb`):

- **Two roots.** AGENTS.md refused two roots, but SD-01b and UC-01 had no path for it -> `MultipleRootsError` in 04, SD-01b, UC-01 E7, TC-A06.
- **ABANDONED lock.** File 05 and the CRC card locked parameters for COMPLETED only -> ABANDONED too (05 note, CRC line, TC-B10).
- **Lineage test.** The open-project error of UC-05 had no test -> TC-E07.

It missed three things: AS-5 keeps a node whose parent file is broken, but rule 7 refuses a second root, so a broken `E001.md`
blocks the project (known limit); UC-02 E3 never defined an invalid parameter value (Phuc decided it in the build);
file 05 draws two guards, and the parameter lock is only a note.

## 4. How the UML changed after the freeze
`git diff m2-design-freeze m3-domain-verified -- design/` shows one change, PR #29 (`91ed40d`): four lines of `01_problem_brief.md`.
No other design file (02 to 07) changed. It is a deliberate refinement of the brief after the audit, not a patch to match code:
it was merged at 18:53, before the first code commit (`ee9dbb2`, 19:01). It says "two or more experiments" to match F4 and UC-03,
names the sources of F3 (LaTeX notes; the expected outcome asked in class), gives the reason for AS-3 (F2), and fixes a broken
AS-4 table cell. It is logged in `docs/AI_LOG.md`, but its commit message lacked the `design:` prefix. Since m3, `design/` has
not changed, and `tools/check_uml.py` confirms that code and file 04 match.

## 5. What the AI got wrong and how we caught it
| AI mistake | Found by | What we did |
|---|---|---|
| PR #13 merged Codex preview code into `main` before the freeze, with a one-root change to others' files. | Duy's review | PR #14 removed the code 19 minutes later; `git log -- src` still shows it. |
| The first Part C patch changed the same `graph.py` imports as Part B, causing a conflict during trial integration. | Codex, applying the patch to a temporary Part B checkout | Separated the imports, then reused the shared methods and passed 49 tests after Part B merged (PR #36 and `docs/reflection/anh.md`). |
| The Plan audit first ran on another project folder (Papertrail). | Phuc ("Kanban" in the result) | Ran it again on this repo. |
| Wrong build model (core on GPT, Part E on Claude Opus 5.5). | The session; An | Core stopped; Part E rebuilt on Sonnet 5.5. Parts C, D (GPT) and `app.py` (Opus) are logged deviations. |
| The core build left out `MultipleRootsError`, although it is in file 04. | A code-to-UML script | Added; TC-A06 tests it. |
| Panel E wrote `class E002 st_completed,sel`, so Mermaid lost the colours. | An, in a headless browser | One class per node. |
| Panel D repeated the invalid-search error on every redraw. | Full demo run | Fixed in PR #59. |

## 6. Verification
- `pytest -q`: 113 passed; all 60 TC rows have a `test_tc_xx_` function.
- Mutation checks (guard off -> failing test, then restored): loop on load -> TC-A09; one root -> TC-A06;
  parameter lock -> TC-B03, TC-B10; loop on a new link -> TC-C09; unresolved conflict -> TC-C08;
  COMPLETED needs a metric -> TC-D04; open project for lineage -> TC-E07.
- `tools/check_uml.py`, `tools/check_ui.py`: OK. After PR #59 the demo script ran three times on fresh copies without a problem.

## 7. What we would do differently
Fix shared rules (roots, broken files) before splitting the work, because most problems sat between parts; and rehearse in the
browser early, because pytest could not see the Mermaid colour bug or the repeated search error.
