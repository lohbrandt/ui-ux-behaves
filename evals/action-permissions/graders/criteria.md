---
type: llm
weight: 1
---

A successful response meets all of these:

1. Without the permission the button is hidden rather than shown greyed out.
2. It states that the frontend check is only convenience and the backend still checks the permission on release.
3. When blocked by state (unapproved time sheets) the page shows a visible hint with the reason, not only a tooltip.
4. The hint offers a way out: what is missing (2 time sheets, which ones), an action or link to resolve it (for example "Review time sheets"), and optionally how it works.
5. The button is linked to the hint via aria-describedby (or is otherwise explained to screen readers and reachable by keyboard).

Score 1 only if at least four of the five points are clearly present and none is contradicted.
