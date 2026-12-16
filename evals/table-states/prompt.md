---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our "Invoices" list has one state for everything that is not a filled table: a spinner over the
whole page while loading, and the sentence "No data" when there are no rows, whether the account
is new, the search matched nothing, or the API call failed. Users regularly think their invoices
were deleted.

Specify the states of this list. Numbered acceptance criteria please.
