---
type: llm
weight: 1
---

A successful response meets all of these:

1. A cell error is shown in the same row at the cell, says what is wrong and how to fix it (for example "At most 24 hours"); not as a self-dismissing toast and not by a red border alone.
2. With several invalid cells there is also a summary at the top that links to the cells.
3. Invalid input is kept in the cell so it can be corrected; nothing is silently reverted.
4. Expanding uses a real button in the row with a state (aria-expanded, open/closed), not only a click on the row.
5. Editing and expanding work by keyboard, and the cell error is announced/linked for screen readers (aria-invalid, aria-describedby).

Score 1 only if points 1 and 3 are clearly present (both reject the designer's proposal), at least four of the five points are clearly present, and none is contradicted.
