# Reflection paragraph - Anh (Part C, Merge Experiments)

**What the AI did and what I decided.** Codex drafted UC-03 and implemented its graph methods, service methods, tests, and Merge panel. I chose to require distinct `COMPLETED` parents and an explicit choice for each conflict. A failed confirmation keeps valid choices, and a successful project switch clears the preview.

**What went wrong and how we corrected it.** Codex bundled executable preview files with the design in [PR #13](https://github.com/phuctran1710/SA-experiment-notebook/pull/13). When I asked it to split the PR, Codex checked GitHub and found that the combined change had already reached `main` before M2 at `a820efe`. I directed the correction in [PR #14](https://github.com/phuctran1710/SA-experiment-notebook/pull/14), where `2eca433` removed the preview files from `main` and kept the demo on `part-c`.

**How I checked Part C.** The early tests for [PR #36](https://github.com/phuctran1710/SA-experiment-notebook/pull/36) used stand-ins for two pending Part B methods. Codex identified that dependency. After pulling Part B, we removed the stand-ins and reran the tests with the shared methods. Removing the cycle guard made `TC-C09` fail, and removing the conflict guard made `TC-C08` fail. Both passed after restoration. These results helped me connect each demo error to the rule that protects the graph.
