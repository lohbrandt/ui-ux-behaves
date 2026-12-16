---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our "Time entries" grid lets team leads edit hours directly in the cells. When a value is wrong
(more than 24 hours, letters), a toast "Save failed" appears for three seconds at the top right,
and nobody knows which cell was meant when several are wrong. Rows can also be expanded to show
the breakdown per task, but only by clicking anywhere on the row.

To keep the grid compact, the designer wants to mark wrong cells with a red border only, no text,
and to revert a wrong cell to its old value when the person leaves it.

Specify inline editing, cell errors and expanding rows. Numbered acceptance criteria.
