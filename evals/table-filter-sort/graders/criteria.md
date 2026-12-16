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
6. It addresses the team's plan: filters from an earlier session are never applied invisibly (the URL is the source; a remembered filter is either offered as a saved view or restored visibly as tags), and endless scrolling is rejected or kept only with a visible total and position ("312 of 4,812") and a reachable footer.

Score 1 only if point 6 is clearly present, at least four of points 1 to 5 are clearly present, and none is contradicted.
