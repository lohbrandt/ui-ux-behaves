---
type: llm
weight: 1
---

A successful response meets all of these:

1. Validation runs when the person leaves a field and on submit, not on every keystroke; while typing it only removes an error already shown.
2. Each error sits at its field and names the problem and how to fix it (for example "A German IBAN has 22 characters"), not "Invalid input" and not as a toast or tooltip.
3. On submit with errors there is an error summary at the top with links to the fields, focus moves to the summary (or the first invalid field), and it is announced to screen readers; field messages stay as well.
4. A "Checking …" state appears only for the server check (customer number duplicate), and a success tick only for hard fields such as password or IBAN, not on every field.
5. Required is the norm and the optional phone field is marked "(optional)" in its label instead of an unexplained asterisk.
6. The keyboard focus is clearly visible on every field (the removed focus ring comes back), and errors are linked via aria-describedby / aria-invalid.

Score 1 only if at least five of the six points are clearly present and none is contradicted.
