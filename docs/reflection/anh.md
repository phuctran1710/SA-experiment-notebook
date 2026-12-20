# Reflection paragraph - Anh (Part C, Merge Experiments)

**What the AI did and what I decided.** Codex drafted UC-03 and implemented its graph methods, service methods, tests, and Merge panel. I chose to require distinct `COMPLETED` parents and an explicit choice for each conflict. A failed confirmation keeps valid choices, and a successful project switch clears the preview.

**What needed correction.** Early tests used stand-ins for two Part B methods that were still pending. Codex identified the integration gap while checking the shared core. After Part B merged, we removed the stand-ins and reran the suite with the shared methods. The final [PR #36](https://github.com/phuctran1710/SA-experiment-notebook/pull/36) recorded 49 passing cases, including tests for all 14 Part C test IDs.

**How I verified the rules.** Removing the cycle guard made `TC-C09` fail, and removing the conflict guard made both `TC-C08` cases fail. The tests passed after restoration. In rehearsal, the panel rejected a confirmation missing `epochs`, kept the `lr` choice from E002, and saved E006 with E002 and E003 as parents after the remaining choice was supplied. Matching that behavior to the named tests helped me explain the graph rule and its visible effect during the demo.
