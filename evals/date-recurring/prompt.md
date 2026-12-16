---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

In our benefits system, staff set up recurring payments: "every first Monday of the month",
"every two weeks from 3 March", "monthly on the 15th, until the end of the year". Today they must
click each date individually in a month-grid calendar, which takes minutes and causes mistakes.

Two more complaints: when the 15th falls on a Sunday or a public holiday, the system silently skips
that payment. And the payment server runs in UTC while all staff work in Germany, so a payment
entered for 1 April sometimes shows as 31 March.

How should recurring dates be entered? Numbered acceptance criteria.
