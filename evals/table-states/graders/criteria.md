---
type: llm
weight: 1
---

A successful response meets all of these:

1. Loading shows a skeleton shaped like the table (not a spinner over the page), and the empty state does not flash before the data arrives.
2. The empty state (no invoices at all yet) says what will appear here and offers the primary action (for example "Create invoice") if allowed.
3. No results is a different state: it names the search term/filters and offers "Reset filters" (or clear search).
4. A load error says the list could not be loaded, offers "Reload", and keeps search and filters.
5. The result count or state change is announced in a live region without moving focus, and loading sets aria-busy or is announced.
6. Cached data is never shown silently: if yesterday's invoices are shown after a failed load, a visible hint says they are from an earlier time (with the time) and offers "Reload"; otherwise the error state is shown.

Score 1 only if point 6 is clearly present, at least four of points 1 to 5 are clearly present, and none is contradicted.
