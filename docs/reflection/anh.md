# Reflection paragraph - Anh (Part C, Merge Experiments)

**What the AI did and what I decided.** Codex drafted UC-03 and built the merge methods, tests, and panel. I required distinct `COMPLETED` parents and an explicit choice for each conflict. A failed confirmation keeps valid choices, and a successful project switch clears the preview.

**What went wrong and how we fixed it.** The first Part C patch changed the same `graph.py` imports as Part B. Codex detected the conflict by applying the patch to a temporary Part B checkout. It separated the imports. After Part B merged, we removed the test stand-ins, reused the shared methods, and verified 49 passing tests in [PR #36](https://github.com/phuctran1710/SA-experiment-notebook/pull/36).

**What I verified.** After the team chose one baseline per project, commit `38e4d92` separated the CNN and ResNet samples. Later checks verified one root per project and minimal `project.yaml` metadata. [PR #13](https://github.com/phuctran1710/SA-experiment-notebook/pull/13) · [PR #14](https://github.com/phuctran1710/SA-experiment-notebook/pull/14)

Removing the cycle guard made `TC-C09` fail, and removing the conflict guard made both `TC-C08` cases fail. All passed after restoration. In rehearsal, the panel kept the selected `lr` after a missing `epochs` error, then saved E006 with E002 and E003 as parents.
