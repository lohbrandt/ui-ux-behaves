---
type: llm
weight: 1
---

A successful response meets all of these:

1. While loading, a skeleton shaped like the table is shown instead of a spinner over the page, and the empty state is not shown before the data has arrived.
2. The empty state of an account without invoices says what will appear here and offers "Create invoice" to people allowed to create one.
3. No results is its own state: it names the search term or filter and offers "Reset filters" or "Clear search".
4. A load error says that the invoices could not be loaded, offers "Reload" and keeps search and filters.
5. Result counts and state changes are announced in a polite live region without moving the focus.
6. Cached invoices are never shown silently: they appear only with a visible hint that gives the time of the data and offers "Reload"; without cached data the error state is shown.

Score 1 only if at least five of the six points are clearly present, point 6 among them, and none is contradicted.
