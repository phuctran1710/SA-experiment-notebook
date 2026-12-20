# Reflection paragraph - Anh (Part C, Merge Experiments)

**What the AI did and what I decided.** Codex drafted UC-03 and built the graph methods, service methods, tests, and Merge panel. I specified that a merge needs distinct `COMPLETED` parents, that disagreements require an explicit choice, and that a successful project switch clears the preview. A rejected confirmation keeps valid choices so the researcher can finish the form.

**What I checked.** Removing the cycle guard in `ExperimentGraph.add_edge` made TC-C09 fail. Removing the conflict guard in `resolve_merge_parameters` made TC-C08 fail. Both passed after restoration. In rehearsal, the app rejected a missing `epochs` choice, kept `lr` from E002, and then saved E006 with E002 and E003 as parents.

**What needed correction.** An earlier AI-assisted integration draft bundled the preview code with the design. After it was merged before M2, I asked for a follow-up PR that restored the design-only tree on `main` and kept the demo on `part-c`.

**What I learned.** Mutation checks show which rule each test actually protects. Keeping those rules in the service and graph also makes the UI failure easy to explain during the demo.
