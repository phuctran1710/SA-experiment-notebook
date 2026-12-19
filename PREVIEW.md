# Local website preview

Run the website from this checkout:

```powershell
.\.venv\Scripts\python.exe run_preview.py --port 8088
```

Open [Experiment Notebook](http://127.0.0.1:8088/). If the virtual environment
needs to be recreated, use Python 3.11 or newer and install
`requirements-preview.txt`.

The launcher creates writable copies of the four-node CNN example
(`image-classification`) and the two-node ResNet example (`resnet-baseline`)
under `.preview-data`. The sidebar opens or creates local projects. To start
a separate test workspace, pass an unused directory to `--workspace`.

Each project can be empty until its first baseline. After that, a new
experiment must have at least one parent in the project. The graph flows
top to bottom and still supports merge nodes with several parents. Opening
a legacy project with multiple roots reports the invalid baselines and
retains the active project.

The baseline form offers common names such as `lr`, `epochs` and
`batch_size`. For a child experiment, the dropdown offers the selected
parent's parameter names. Selecting a name shows its inherited value for
an override. Parameters without overrides are copied when the child is
saved. **Add new parameter** adds a custom name to the form. Once saved on
the child, the custom name becomes a choice for its descendants.

| Use Case | Browser check |
|---|---|
| UC-01 Manage Projects | Open the CNN and ResNet samples separately. Each has exactly one baseline. Reopen a project to verify saved experiments. |
| UC-02 Record & Branch | Create a project and record its baseline from the suggested names. Create a child, override one inherited value, and use **Add new parameter** for a new key. |
| UC-03 Merge | Preview E002 and E003. Choose `lr` from E002 and `epochs` from E003, then confirm. Leaving `epochs` blank exercises the unresolved-conflict guard. |
| UC-04 Run & Record Results | Start a planned experiment, add a numeric metric and complete it. Completing a running node with zero metrics exercises the state guard. |
| UC-05 Explore Lineage | Select E004 in the graph or experiment list. Its ancestors include E001 exactly once. |
| UC-06 Search & Filter | Use status, a numeric parameter range, a metric threshold or a notes keyword. Apply a minimum greater than the maximum to exercise the range guard. |

Run domain verification with `.\.venv\Scripts\python.exe -m pytest -q`.
The preview uses the revised TC-A06 (reject a project with multiple roots)
and TC-B09 (reject a second baseline without writing either graph or data).
The cross-project lineage fixture uses the separate ResNet example.

Final verification for this revision covered all 58 Test Case IDs in 63
passing pytest cases, all six Use Cases in a browser, and seven mutation
checks. The two root guards were tested alongside the five original guards.

The [manual checklist workbook](docs/CHECKLIST_TEST_THU_CONG_EXPERIMENT_NOTEBOOK.xlsx)
contains all 58 Test Plan IDs and three additional UI checks.

This functional preview is available on `part-c` for review in
[Draft PR #13](https://github.com/phuctran1710/SA-experiment-notebook/pull/13).
The course OpenCode Plan audit and milestone tags remain separate
checkpoints in the [delivery tracker](docs/BRANCH_DELIVERY_TRACKER.md).
