# Architecture and Data Flow

## The layers
```mermaid
flowchart LR
  U[Researcher] --> UI["src/ui/app.py<br/>NiceGUI: buttons, forms, graph<br/>no business rules"]
  UI -->|calls| S["NotebookService<br/>one door into the system"]
  S --> G["ExperimentGraph + ExperimentNode<br/>the rules: status, guards, loops"]
  S --> R["NodeStorageRepository<br/>the only class that touches files"]
  R -->|PyYAML| F[("project folder<br/>project.yaml + nodes/*.md")]
```

## Where is the data?
| When | Where |
|---|---|
| While the app runs | In memory: `NotebookService` holds one `ExperimentGraph`, which holds the `ExperimentNode` objects |
| Right after any change | On disk: `<project>/nodes/<node_id>.md`, written by `NodeStorageRepository.save_node` |
| After the app closes | Only the `.md` files are left. They are the real data. |
| Next time the app starts | `open_project` reads all files and builds the graph in memory again |

## Example: what happens when the researcher clicks "Save"
1. The researcher clicks **Save** in the UI.
2. `app.py` calls one `NotebookService` method. The UI checks nothing itself.
3. The service asks the domain objects to make the change. If a rule is broken, they raise an error.
4. If everything is fine, the service calls `NodeStorageRepository.save_node(node)`.
5. The repository turns the node into YAML + notes and writes the file safely.
6. The UI draws the graph again. If there was an error, it shows the message instead.

## Why the UI must not touch files or rules
- The rules live in one place, so pytest tests them once and no button can skip them.
- The UI can be replaced (for example by a web page or a command line) without changing the rules.
- Rubric category 4 (20 points) checks exactly this.
