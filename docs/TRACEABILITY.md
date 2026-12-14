# Requirements Traceability Matrix

Each requirement is linked to a use case, classes and tests, so we can show the design
comes from the stakeholder. Each member fills the rows for their part.

| Req | Requirement | Source | Use case | Classes / methods | Tests | Owner |
|---|---|---|---|---|---|---|
| R1 | Many projects, one graph each | Interview F2 | UC-01 | `NotebookService.create_project`, `open_project` | TC-A01, A02, A03, A10 | A |
| R2 | Data in readable files that survive a restart | Handout, F3 | UC-01 | `NodeStorageRepository.save_node`, `load_all` | TC-A04, A12 | A |
| R3 | Lineage kept after reopening, with several parents | F4, F5 | UC-01 | `ExperimentGraph.from_nodes`, `roots` | TC-A05, A06 | A |
| R4 | Broken or hand-edited files do not crash the app | AS-5 | UC-01 | `LoadReport`, `_parse_file` | TC-A07, A08, A11, A13 | A |
| R5 | No loops | Handout guard 3 | UC-01, UC-03 | `CycleDetectedError` | TC-A09, TC-C.. | A, C |
| R6 | Store title, changed parameters, equation, expected outcome, result | F3 | UC-02, UC-04 | `ExperimentNode` | TC-B.., TC-D.. | B, D |
| R7 | Mix two experiments into one | F4 | UC-03 | | TC-C.. | C |
| R8 | COMPLETED needs at least one metric | Handout guard 1 | UC-04 | | TC-D.. | D |
| R9 | Parameters locked after COMPLETED | Handout guard 2 | UC-02 | `branch_child` | TC-B.. | B |
| R10 | See where an experiment came from; decide the direction | F5 | UC-05 | `NotebookService.get_lineage`, `ExperimentGraph.ancestors`, `descendants`, `Lineage` | TC-E.. | E |
| R11 | Search by status, parameter, metric, keyword | Handout, AS-8 | UC-06 | `GraphSearchEngine` | TC-D.. | D |
