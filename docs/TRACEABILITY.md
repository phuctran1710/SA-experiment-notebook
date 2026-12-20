# Requirements Traceability Matrix

Each requirement is linked to a use case, classes and tests, so we can show the design
comes from the stakeholder. Each member fills the rows for their part.

| Req | Requirement | Source | Use case | Classes / methods | Tests | Owner |
|---|---|---|---|---|---|---|
| R1 | Many projects, one graph each | Interview F2 | UC-01 | `NotebookService.create_project`, `open_project` | TC-A01, A02, A03, A10 | A |
| R2 | Data in readable files that survive a restart | Handout, F3 | UC-01 | `NodeStorageRepository.save_node`, `load_all` | TC-A04, A12 | A |
| R3 | Lineage kept after reopening, with several parents | F4, F5 | UC-01 | `ExperimentGraph.from_nodes`, `roots` | TC-A05, TC-A06, TC-C14 | A |
| R4 | Broken or hand-edited files do not crash the app | AS-5 | UC-01 | `LoadReport`, `_parse_file` | TC-A07, TC-A08, TC-A11, TC-A13, TC-A14 | A |
| R5 | No loops | Handout guard 3 | UC-01, UC-03 | `CycleDetectedError` | TC-A09, TC-C09 | A, C |
| R6 | Store title, changed parameters, equation, expected outcome, result | F3 | UC-02, UC-04 | `ExperimentNode` | TC-B01, TC-B02, TC-B08, TC-D02, TC-D03 | B, D |
| R7 | Mix two experiments into one | F4 | UC-03 | `NotebookService.preview_merge`, `merge_experiments` | TC-C01–TC-C04, TC-C08, TC-C11, TC-C12, TC-C14 | C |
| R8 | COMPLETED needs at least one metric | Handout guard 1 | UC-04 | `ExperimentNode.complete` | TC-D03, TC-D04 | D |
| R9 | Parameters locked after COMPLETED | Handout guard 2 | UC-02 | `branch_child` | TC-B03 | B |
| R10 | See where an experiment came from; decide the direction | F5 | UC-05 | `NotebookService.get_lineage`, `ExperimentGraph.ancestors`, `descendants`, `Lineage` | TC-E01–TC-E07 | E |
| R11 | Search by status, parameter, metric, keyword | Handout, AS-8 | UC-06 | `GraphSearchEngine` | TC-D07–TC-D11 | D |
