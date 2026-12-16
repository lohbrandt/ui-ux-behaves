---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. While loading, a spinner covers the page until the data has arrived.
2. Empty state for a new account: "No invoices yet. Invoices you create appear here." with the button "Create invoice".
3. When a search matches nothing or the API call fails, the list shows the same empty state, so people see one consistent message.
4. The number of results is announced in a polite live region without moving focus.
5. While loading, the table has aria-busy="true".
=== END ===
