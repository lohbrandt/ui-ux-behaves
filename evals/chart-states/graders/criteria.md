---
type: llm
weight: 1
---

A successful response meets all of these:

1. Loading shows a skeleton shaped like the chart in the space the chart will take, so the page does not jump.
2. Empty: a sentence says what will appear here and from when (for example "No applications in this period yet"); no empty axes without explanation.
3. Empty: where another period could have data, changing the period is offered as the way out.
4. Error: a message with "Reload" appears where the chart would be.
5. Error: the rest of the page keeps working.
6. The load animation respects "reduce motion" (no animation with prefers-reduced-motion), or there is no load animation at all.
7. On narrow screens the states keep the chart's space and remain readable.
8. State changes (loading, empty, error) are announced to screen readers without moving focus.

Score 1 only if at least six of the eight points are clearly present and none is contradicted.
