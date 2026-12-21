---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

In our household budget planner, a panel "Your income" has three fields (monthly net income,
share paid by a partner in percent, monthly savings target in euros) and an "Apply" button. The
results below are only recalculated after "Apply". People type new values, switch to the
"Overview" tab or reload the page, and their input is gone. Nothing on the panel says that the
values are not applied yet, so some people believe the results already use the new numbers.

A developer suggests: turn the "Apply" button orange while there are values that are not applied.

Design the behaviour for input that is not applied yet. Numbered acceptance criteria please.
