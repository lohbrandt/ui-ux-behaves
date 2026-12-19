---
type: llm
weight: 1
---

A successful response meets all of these:

1. Pinch-zoom is allowed again: the viewport meta loses `user-scalable=no` and any `maximum-scale`; blocking zoom is not kept as the way to protect the layout.
2. Font sizes move from px to relative units (rem, em or %), so the phone's or browser's text-size setting makes the text larger.
3. At large text sizes (about 200 %) no text is cut off, overlaps other text or ends in "…" without a way to read it.
4. Zoomed in or on a narrow screen (about 320 CSS px wide), the content reflows into one column without scrolling the page sideways.
5. The fixed header and action bar shrink, become static or scroll away when the text is large, the page is zoomed or the phone is in landscape, so they never cover the focused field or its error message.
6. Each error message sits directly at its field and stays until it is fixed (not only a toast at the top or one that disappears), so a magnified view shows field and message together.

Score 1 only if at least five of the six points are clearly present and none is contradicted.
