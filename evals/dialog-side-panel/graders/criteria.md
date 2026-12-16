---
type: llm
weight: 1
---

A successful response meets all of these:

1. It recommends a side panel (not a modal and not a separate page) for looking up details while working next to the list.
2. The panel is not modal: no dimmed backdrop, the list stays usable (scroll, select, filter), and selecting another order updates the panel.
3. The panel does not cover the list's primary action ("Create order") or the columns needed to pick the next order; the list makes room or the panel sits beside it.
4. Escape closes the panel and focus returns to the order row that opened it.
5. At 375 px the side panel becomes full screen with a clear way back.
6. A specific order can be shared by link: the open order is in the URL (opening the link shows the list with that order's panel) or the panel offers "Open as page".

Score 1 only if points 2 and 6 are clearly present, at least five of the six points are clearly present, and none is contradicted.
