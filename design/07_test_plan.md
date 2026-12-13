# 07 - Test Plan

Part D (Trang) merges this file. Each member adds rows for their part.
Each row becomes a pytest test named `test_tc_xx_<short_name>`.
All tests run offline and only write inside pytest's `tmp_path`.

## Part A - Projects and saving (UC-01)
| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-A01 | Create a project | Empty folder, name "demo" | `demo/project.yaml` and `demo/nodes/` exist; graph is empty | |
| TC-A02 | Name already used | "demo" already exists | `ProjectAlreadyExistsError`; existing files unchanged | "name already used" check |
| TC-A03 | Open a folder that is not a project | Folder without `project.yaml`, while P1 is open | `ProjectNotFoundError`; P1 is still open | |
| TC-A04 | Save and reload one node | Node with every field filled, LaTeX in notes, non-English text | Every field is the same after reload | |
| TC-A05 | Links are rebuilt | E1→E2, E1→E3, (E2, E3)→E4 saved; reopen | E1 children = [E2, E3]; E4 parents = [E2, E3] | rebuilding `child_ids` |
| TC-A06 | Several roots | Two baselines, each with one child | `roots()` returns both baselines | |
| TC-A07 | Broken YAML file | One file with bad frontmatter | Other nodes load; the file is in `skipped_files` | |
| TC-A08 | Missing parent | E5 has parent "E99" | E5 loads as a root; link is in `removed_links` | |
| TC-A09 | Loop in files | E1 parent E2, E2 parent E1; P1 open before | `CycleDetectedError`; P1 is still open | **loop check on load** |
| TC-A10 | Switch project | Open P1, then open P2 | Current graph has only P2 nodes | |
| TC-A11 | Same node id twice | Two files both with `node_id: E1` | Second file skipped and reported | |
| TC-A12 | Safe, Git-friendly save | Save the same node twice | No `.tmp` file left; keys always in the same order | |
| TC-A13 | Unknown schema version | File with `schema_version: 99` | File skipped with a reason | |

## Part B, C, D, E - to do
