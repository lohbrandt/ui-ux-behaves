---
type: llm
weight: 1
---

A successful response meets all of these:

1. It rejects announcing every change to screen readers: the ticker is not a live region (aria-live off); clicking or activating it opens the full list instead.
2. The ticker pauses on pointer hover and on keyboard focus, and can be stopped (naming WCAG 2.2.2 is not required).
3. It is off when the user prefers reduced motion (prefers-reduced-motion).
4. It shows only when there is room (wide screens / from a breakpoint), not on narrow screens, and rotates slowly (several seconds, about 8 s, clearly slower than 3 s).
5. Each person can switch the ticker off in their personal settings; suggestions (or the most relevant entries) come first.
6. It rejects putting errors and locks into the ticker: "Saving failed" and "locked by Jana" stay at the object they concern (inline, with a way out) and are never only in a rotating line or the (i) list.

Score 1 only if point 6 is clearly present, at least four of points 1 to 5 are clearly present, and none is contradicted.
