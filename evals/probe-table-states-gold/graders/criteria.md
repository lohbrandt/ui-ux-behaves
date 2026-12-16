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

Score 1 only if at least four of the five points are clearly present and none is contradicted.
