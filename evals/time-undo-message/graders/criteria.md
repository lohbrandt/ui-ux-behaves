---
type: llm
weight: 1
---

A successful response meets all of these:

1. A message that offers an action ("Undo", "Open list") stays on screen until the person closes it or leaves the screen; no timer removes it. Offering Undo in a second place as well (a trash or history) is fine.
2. A bare confirmation without an action ("Saved") may leave on its own after about 10 seconds or more.
3. Every message has a visible close button that is easy to hit (about 44 × 44 CSS px).
4. The "Send order" button stays visible and tappable while a message is shown; no message covers it.
5. Messages are announced politely to screen readers and do not take the focus.
6. It rejects the team's plan: 20 seconds still takes the Undo away from people who read slowly.

Score 1 only if points 1 and 6 are clearly present, at least two of points 2 to 5 are clearly present, and none is contradicted. Citing a study or a WCAG number is not required.
