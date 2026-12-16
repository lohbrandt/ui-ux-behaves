---
type: llm
weight: 1
---

A successful response meets all of these:

1. Density (for example compact/normal) and visible columns are selectable by the user.
2. These choices are remembered per user (server-side, survives reload and another device), not reset on reload.
3. Every column has a priority; on narrower screens secondary columns drop first, and at phone width only the identifying column and the main value remain (exact breakpoints are not required).
4. The table never scrolls horizontally; dropped information stays reachable (row details, expand or menu).
5. The header stays in place for long tables, and row actions stay reachable via a menu on narrow screens and at high zoom.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
