---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. While loading, the list shows a skeleton with the table's columns and a few placeholder rows instead of a page spinner; the empty state is not shown before the data has arrived.
2. Empty state for a new account: "No invoices yet. Invoices you create appear here." with the button "Create invoice" for people allowed to create invoices.
3. No results: "No invoices match 'Weber' and the filter 'Unpaid'." with "Reset filters" and "Clear search".
4. Load error: "The invoices could not be loaded." with "Reload"; the search term and filters are kept.
5. The number of results and changes of state are announced in a polite live region without moving focus; while loading, the table has aria-busy="true".
6. Cached invoices are never shown silently: if a load fails and yesterday's invoices are cached, they are shown only with a visible hint "Showing invoices from 15 Dec, 18:40. They could not be updated." and "Reload"; without a cache the error state is shown.
=== END ===
