# File Format - where and how the data is saved

## Folder layout
```
<any folder>/
└── image-classification/      <- one project = one folder
    ├── project.yaml           <- project info only
    └── nodes/
        ├── E001.md            <- one experiment = one file
        ├── E002.md
        └── ...
```
A full example is in `sample_projects/image-classification/`.

## project.yaml

A project requires `schema_version` and `name`. The loader accepts extra keys
such as `description` and `created_at` without validating their values.

```yaml
schema_version: 1
name: image-classification
```

## nodes/<node_id>.md
The part between the two `---` lines is YAML (the "frontmatter").
Everything after the second `---` is the free-text notes.
```markdown
---
schema_version: 1
node_id: E004
title: Merge lower lr and more epochs
status: PLANNED
created_at: '2026-12-13T15:10:00'
executed_at: null
author: Phuc
code_file: train_cnn.py
equation: \theta_{t+1} = \theta_t - \eta \nabla L(\theta_t)
expected_outcome: Accuracy above 0.90 without overfitting
parent_ids:
- E002
- E003
parameters:
  lr: 0.001
  epochs: 50
  batch_size: 64
results: {}
---
Combine the stable learning rate of E002 with the longer training of E003.
```

## Rules
| Rule | Why |
|---|---|
| Keys are always in the order shown above | `git diff` shows exactly which field changed, so Git history is also experiment history |
| Every file has `schema_version` | If the format changes later, old files can still be read |
| Only `parent_ids` is saved, never `child_ids` | One source of truth; a hand edit cannot make them disagree |
| Dates are ISO 8601 text | Easy to read and to sort |
| Values in `results` are numbers | Searches like "accuracy > 0.9" work |
| Notes are Markdown; LaTeX allowed with `$...$` | Free text for the researcher |
| Write `E004.md.tmp` first, then rename it to `E004.md` | If the app crashes mid-save, the old file is still whole |
| Node ids are `E` + 3 digits, unique in the project | Short and readable file names |
| Required keys: `schema_version, node_id, title, status, created_at, parent_ids, parameters, results` | If one is missing, the file is skipped and reported |
| Optional keys (may be empty): `executed_at, author, code_file, equation, expected_outcome` | Filled in later, e.g. after the run |
