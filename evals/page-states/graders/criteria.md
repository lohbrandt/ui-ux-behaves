---
type: llm
weight: 1
---

A successful response meets all of these:

1. Loading shows a skeleton of the page (not a spinner over the page); empty states do not flash before the data; for long loads it says what is being done.
2. Loading is announced ("Loading") and the area carries aria-busy.
3. A load failure shows a message with the reason in user language and "Reload", never a blank page.
4. No access has its own page (not a 404) saying there is no access and why, with a way back.
5. The no-access page says who can grant access (for example the file owner or an admin) or how to request it.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
