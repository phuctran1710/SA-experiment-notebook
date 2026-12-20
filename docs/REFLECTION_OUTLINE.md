# Reflection outline (2 pages, about 900-1000 words)

Rubric 5 asks for: discrepancies caught in OpenCode Plan mode, how the UML changed,
and concrete UML diff examples, not general remarks. Every section below names its evidence
(commit, PR or file) so each claim can be checked in Git.
Each member writes one paragraph for their own part; Duy merges them into sections 3 to 6.

## 1. Process and checkpoints (about 80 words)
- Timeline with the Git evidence:
  - M1 commit `c8904b0` (20/12 18:02).
  - Plan audit fixes `d6028fb`; tag `m2-design-freeze` on `b89937c` (18:35).
  - Core build `ee9dbb2` (19:01).
  - Parts B, C, E domain code merged (PR #36, #37; 56 tests pass at `fe88db8`). Part D: [PR, time].
  - Panels A and B merged (PR #40); `src/ui/app.py`: [PR, time].
  - `m3-domain-verified`: [commit, time].
  - `m4-final-submission`: [commit, time].
- Working method: one `design/parts/part_x.md` per member, merged into files 02 to 07.

## 2. From interview to design (about 150 words)
- Interview: [sessions, dates, lengths]. Findings F1-F9 lead to UC-01 to UC-06.
- One example traced end to end: F4 "two or more parents, values may clash"
  -> AS-4 -> UC-03 -> `UnresolvedMergeConflictError` -> TC-C rows.
- Where we chose differently from the stakeholder, and why:
  - One root per project (AS-3) although F7 allows extra trees.
  - Merge parents must be COMPLETED (AS-12).

## 3. What the Plan-mode audit caught (about 200 words, the core of the report)
Source: `docs/AI_LOG.md`, entry "OpenCode Plan-mode audit before m2" (GPT-6.2 Sol Pro, read-only).
Pick 2-3 examples and show each one as before -> after:
- Multi-root refusal had no exception: `MultipleRootsError` was added to 04, SD-01b, UC-01 E7 and TC-A06.
- ABANDONED parameter lock was missing in 05 and 03 (05 note, CRC line, TC-B10).
- Lineage tests: TC-E07 added and traced.
- What the audit did NOT catch, and how we found it:
  - A broken root file makes its children roots, so the whole project is refused (conflict with AS-5 / D1).
    Found by opening a copy of the sample with `E001.md` broken. Decision: [kept / changed].
  - UC-02 E3 never defined an "invalid parameter value". Found during the Part B build;
    Phuc decided: only str, int, finite float, bool (AI_LOG, Part B build).
  - [05 shows only two guard conditions, if still true].

## 4. How the UML changed after the freeze (about 150 words)
Command: `git diff m2-design-freeze m3-domain-verified -- design/`
- One row per change: file, what changed, why, commit.
  - PR #29 `91ed40d`: `01_problem_brief.md` wording only (F3 sources, AS-3 reason, AS-4 table cell).
  - [orphan / multi-root decision, if changed].
  - [any change found during Build].
- State clearly: no class, method, state or test was changed silently.

## 5. What the AI got wrong and how we caught it (about 200 words)
- Preview code reached `main` before the freeze:
  - PR #13 (`a820efe`) merged Codex preview code (`e8cb0ab`, `38e4d92`).
  - PR #14 (`2eca433`) removed it from `main`.
  - Lesson: check "Files changed" before merging.
- The single-root change edited other members' files without asking. The team then made it a team decision.
- Wrong build model, three times, all caught before or at commit:
  - Core: the first OpenCode session ran on GPT; stopped before writing code.
  - Part E: the first session ran on Claude Opus 5.5; its code was discarded and rebuilt on Sonnet 5.5.
  - Part C: built with Codex (GPT-6) because Claude was unavailable; logged as a deviation from AGENTS.md section 8.
- Missing collaborators: Part C first ran against test-only stand-ins for two Part B helpers,
  then removed them after Part B was merged.
- Panel B: the "inherit parameter" picker was empty when a parent was already selected; found by a UI test and fixed.
- UML-to-code check after the core build:
  - Every class and method was compared with file 04 by script.
  - One private helper (`_to_datetime`) was accepted.
- [each member: one concrete AI mistake in their own part, and the test or review that caught it]

## 6. Verification (about 100 words)
- `pytest -q`: [N passed]. Every TC row in 07 has a `test_tc_xx_` function ([60/60]).
- Mutation check, one line per guard (guard removed -> failing test):
  - Loop on load -> TC-A09 (Phuc).
  - Parameter lock (COMPLETED, ABANDONED) -> TC-B03, TC-B10 (Phuc for Hoang).
  - `CycleDetectedError` on a new link -> TC-C09 (Anh).
  - Unresolved merge conflict -> TC-C08 (Anh).
  - Active-project check in lineage -> TC-E07; unknown id -> TC-E04 (An).
  - COMPLETED needs a metric -> [TC-D04] (Trang).

## 7. What we would do differently (about 80 words)
- Freeze shared rules (roots, file errors) before splitting the work.
- One person merges PRs; check "Files changed" every time.
- Run a longer interview and plan the questions in advance.
