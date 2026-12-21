---
type: llm
weight: 1
---

A successful response meets all of these:

1. Fields are validated when the person leaves them and on submit, not on every keystroke; while the person types, an error already shown may disappear as soon as the input is valid.
2. Each error is shown at its field and says what is wrong and how to fix it (for example "A German IBAN has 22 characters"); there is no generic "Invalid input", no toast and no tooltip for it.
3. On submit with errors, an error summary at the top links to each invalid field and receives the focus (or the focus moves to the first invalid field).
4. "Checking …" is shown only for the server check of the customer number, and a success tick only on hard fields such as password or IBAN, not on every field.
5. The optional phone field says "(optional)" in its label; there are no unexplained asterisks.
6. The focus ring (keyboard focus) is visible on every field, and each error is linked to its field with aria-describedby or aria-invalid.

Score 1 only if at least five of the six points are clearly present and none is contradicted.
