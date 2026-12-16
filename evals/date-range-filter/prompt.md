---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our reports page filters by period with two separate date fields "From" and "To". People
regularly enter an end before the start and get an empty report without explanation. Usage logs
show that 80 % of filters are "last 30 days", "this month" or "last quarter", typed by hand each
time.

Specify the period filter. Numbered acceptance criteria please.
