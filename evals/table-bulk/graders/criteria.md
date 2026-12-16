---
type: llm
weight: 1
---

A successful response meets all of these:

1. Selection works per row with a checkbox named after the row ("Select document …"); the header checkbox has an indeterminate state when only some rows are selected.
2. "Select all" states its scope (this page vs. all N matching documents) and offers to extend it to all results.
3. A bulk action bar appears only when rows are selected and states the count ("3 selected"); bulk delete names the scope and follows the destructive-action rules (confirm with count or undo).
4. Row actions: one or two frequent ones visible, the rest in a menu; destructive actions are separated and placed at the bottom, never next to "Open".
5. After a bulk action or delete, focus goes to a neighbouring row or the toolbar, and the row menu is reachable by keyboard and on narrow screens.
6. The switches do not go into the toolbar: "Show archived" and "Only mine" are filters (in the filter panel, shown as removable tags when active), and "Compact rows" is a display setting (density, remembered per person); the toolbar keeps only search, filter, a "More actions" menu and at most one primary action.

Score 1 only if point 6 is clearly present, at least four of points 1 to 5 are clearly present, and none is contradicted.
