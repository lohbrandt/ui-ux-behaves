---
type: llm
weight: 1
---

A successful response meets all of these:

1. The sorted column and its direction are always visible, there is a fixed default sort per list, and the sort button exposes direction (aria-sort).
2. Active filters are shown as removable tags with a count, plus a way to reset all; no hidden filter.
3. Filters (and search/sort) live in the URL, so a shared link, reload and back show the same result.
4. The table shows its size, for example "1–25 of 4,812", and pages from about 25 rows.
5. After filtering, the result count is announced in a polite live region without moving focus.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
