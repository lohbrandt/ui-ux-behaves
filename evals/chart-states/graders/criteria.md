---
type: llm
weight: 1
---

A successful response meets all of these:

1. Loading shows a skeleton shaped like the chart and reserves its space, so the page does not jump.
2. Empty: a sentence says what will appear here and from when (for example "No applications in this period yet"), with changing the period as the way out; no empty axes without explanation.
3. Error: a message with "Reload" appears where the chart would be; the rest of the page keeps working.
4. The load animation respects "reduce motion" (no animation with prefers-reduced-motion).
5. On narrow screens the states keep the chart's shape/space and remain readable.
6. State changes (loading, empty, error) are announced to screen readers without stealing focus.

Score 1 only if at least four of the six points are clearly present and none is contradicted.
