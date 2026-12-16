---
type: llm
weight: 1
---

A successful response meets all of these:

1. Recurring dates use their own expression input (frequency, interval, day rule, start, end/count), not a day grid where each date is clicked.
2. The input shows a plain-language summary of the rule ("Every first Monday of the month, until 31 Dec 2026").
3. It previews the next few concrete dates in the local format so the person can check the rule.
4. Invalid or impossible rules (for example the 31st in months without one) are explained with a suggestion, at the input.
5. It is fully operable by keyboard with visible labels; the start date field follows the normal date-field rules (typing, format visible).

Score 1 only if at least four of the five points are clearly present and none is contradicted.
