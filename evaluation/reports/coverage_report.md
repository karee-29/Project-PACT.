# PACT Dataset Coverage Report

- Current records: **50**
- Target records: **200**
- Remaining to target: **150**
- Source counts: `{'synthetic': 50}`

## Language × intent coverage

| Language | Intent | Current | Target | Gap |
|---|---|---:|---:|---:|
| en | CONFIRMATION | 1 | 3 | 2 |
| en | CANCELLATION | 1 | 3 | 2 |
| en | DEFERRED | 1 | 3 | 2 |
| en | MODIFICATION | 1 | 3 | 2 |
| en | CONDITIONAL | 1 | 3 | 2 |
| en | INFORMATIONAL | 0 | 3 | 3 |
| en | UNKNOWN | 1 | 3 | 2 |
| hi | CONFIRMATION | 1 | 3 | 2 |
| hi | CANCELLATION | 1 | 3 | 2 |
| hi | DEFERRED | 1 | 3 | 2 |
| hi | MODIFICATION | 1 | 3 | 2 |
| hi | CONDITIONAL | 1 | 3 | 2 |
| hi | INFORMATIONAL | 0 | 3 | 3 |
| hi | UNKNOWN | 1 | 3 | 2 |
| ta | CONFIRMATION | 1 | 3 | 2 |
| ta | CANCELLATION | 1 | 3 | 2 |
| ta | DEFERRED | 1 | 3 | 2 |
| ta | MODIFICATION | 1 | 3 | 2 |
| ta | CONDITIONAL | 1 | 3 | 2 |
| ta | INFORMATIONAL | 0 | 3 | 3 |
| ta | UNKNOWN | 1 | 3 | 2 |
| te | CONFIRMATION | 1 | 3 | 2 |
| te | CANCELLATION | 1 | 3 | 2 |
| te | DEFERRED | 1 | 3 | 2 |
| te | MODIFICATION | 1 | 3 | 2 |
| te | CONDITIONAL | 1 | 3 | 2 |
| te | INFORMATIONAL | 0 | 3 | 3 |
| te | UNKNOWN | 1 | 3 | 2 |
| kn | CONFIRMATION | 1 | 3 | 2 |
| kn | CANCELLATION | 1 | 3 | 2 |
| kn | DEFERRED | 1 | 3 | 2 |
| kn | MODIFICATION | 1 | 3 | 2 |
| kn | CONDITIONAL | 1 | 3 | 2 |
| kn | INFORMATIONAL | 0 | 3 | 3 |
| kn | UNKNOWN | 1 | 3 | 2 |
| ml | CONFIRMATION | 1 | 3 | 2 |
| ml | CANCELLATION | 1 | 3 | 2 |
| ml | DEFERRED | 1 | 3 | 2 |
| ml | MODIFICATION | 1 | 3 | 2 |
| ml | CONDITIONAL | 1 | 3 | 2 |
| ml | INFORMATIONAL | 0 | 3 | 3 |
| ml | UNKNOWN | 1 | 3 | 2 |
| bn | CONFIRMATION | 1 | 3 | 2 |
| bn | CANCELLATION | 1 | 3 | 2 |
| bn | DEFERRED | 1 | 3 | 2 |
| bn | MODIFICATION | 1 | 3 | 2 |
| bn | CONDITIONAL | 1 | 3 | 2 |
| bn | INFORMATIONAL | 0 | 3 | 3 |
| bn | UNKNOWN | 1 | 3 | 2 |
| mr | CONFIRMATION | 1 | 3 | 2 |
| mr | CANCELLATION | 1 | 3 | 2 |
| mr | DEFERRED | 1 | 3 | 2 |
| mr | MODIFICATION | 1 | 3 | 2 |
| mr | CONDITIONAL | 1 | 3 | 2 |
| mr | INFORMATIONAL | 0 | 3 | 3 |
| mr | UNKNOWN | 1 | 3 | 2 |

## Limitations

- Step 1 labels are provisional; human review is still required.
- A balanced count does not guarantee linguistic quality or representativeness.
- Hinglish and Tanglish are tracked separately from the eight base languages.
- Expansion backlog entries are tasks, not populated messages.
- Assign development/validation/holdout splits only after review and deduplication.
- CONDITIONAL remains distinct from INFORMATIONAL; update the Step 3 annotation schema accordingly.
