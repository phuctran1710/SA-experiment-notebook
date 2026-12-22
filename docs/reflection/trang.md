# Reflection paragraph - Trang (Part D, UC-04 and UC-06)

**My contribution and design corrections.** Codex drafted Part D's design, lifecycle/search methods and Run/Search panel. My review identified inconsistent range names, missing static search and incomplete validation/locking contracts. I requested parameter_min/parameter_max, static search, InvalidMetricError for NaN/inf, InvalidSearchCriteriaError for missing criteria, OSError for save failures, ABANDONED locking and read-only results. Commit `5f13b02` implemented these corrections. [PR #18](https://github.com/phuctran1710/SA-experiment-notebook/pull/18)

**Domain verification.** [PR #43](https://github.com/phuctran1710/SA-experiment-notebook/pull/43) added TC-D01 to TC-D15, with 57 parametrized cases and 113 passing repository tests. The deliberate mutation removed the completion-metric guard. `test_tc_d04_reject_completion_without_metric` failed because MissingMetricError was absent, then passed after restoration. This demonstrated guard coverage.

**UI mistakes and attribution.** The initial [PR #53](https://github.com/phuctran1710/SA-experiment-notebook/pull/53) panel displayed error notifications when no project was open and a broken title separator. Phuc found both during review and fixed them in `32a33b8`, using the empty-state message and a hyphen.

Duy's demo session later found repeated invalid-search notifications on unrelated redraws and identical Start/Record metric messages. His fix `9fdc9f2` announced search errors only on Search clicks and displayed the recorded metric explicitly. [PR #59](https://github.com/phuctran1710/SA-experiment-notebook/pull/59)

**Lesson.** Passing domain tests needed UI review alongside them. Phuc's and Duy's corrections exposed gaps in the generated panel.
