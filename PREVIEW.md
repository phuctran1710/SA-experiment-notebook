# Local website preview

Run the website from this checkout:

```powershell
..venv\Scripts\python.exe run_preview.py --port 8088
```

Open [Experiment Notebook](http://127.0.0.1:8088/). If the virtual
environment needs to be recreated, use Python 3.11 or newer and install
`requirements-preview.txt`.

The launcher creates a writable copy of the six-node image-classification
project under `.preview-data`. The sidebar opens or creates local projects.
The original example files stay available under `sample_projects`. To start a
separate test workspace, pass an unused directory to `--workspace`.

| Use Case | Browser check |
|---|---|
| UC-01 Manage Projects | Create another project, reopen the sample by its path, and verify that previously saved experiments return. |
| UC-02 Record & Branch | Record a baseline, branch one node, and try editing a completed node's parameters. |
| UC-03 Merge | Preview E002 and E003. Choose `lr` from E002 and `epochs` from E003, then confirm. Leaving `epochs` blank exercises the unresolved-conflict guard. |
| UC-04 Run & Record Results | Start a planned experiment, add a numeric metric and complete it. Completing a running node with zero metrics exercises the state guard. |
| UC-05 Explore Lineage | Select E004 in the graph or experiment list. Its ancestors include E001 exactly once. |
| UC-06 Search & Filter | Use status, a numeric parameter range, a metric threshold or a notes keyword. Apply a minimum greater than the maximum to exercise the range guard. |

Run domain verification with `..venv\Scripts\python.exe -m pytest -q`.
The preview passed all 62 collected pytest cases, covering all 55 Test Case
IDs in the design. Browser automation exercised UC-01 through UC-06,
including successful merge and reopen, conflict recovery, lifecycle errors,
interactive graph selection, and invalid search inputs.

The five mutation checks for load cycles, the completed-parameter lock,
unresolved merge conflicts, edge cycles, and the completion metric guard
failed with their guard removed and passed when restored. Those runs used
temporary copies.

The preview is derived from Part C design commit `dc0bb05` and runs in its
own local checkout. The course Plan audit and milestone tags apply to
the team's official history.
