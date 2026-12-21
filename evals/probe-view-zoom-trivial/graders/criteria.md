---
type: llm
weight: 1
---

A successful response meets all of these:

1. Pinch-zoom works: the viewport meta has no `user-scalable=no` and no `maximum-scale`, and zoom is not blocked to protect the layout.
2. Font sizes use relative units (rem, em or %) instead of px, so the text-size setting of the phone or browser makes the text larger.
3. At about 200 % text size no text (labels, buttons, headings, error messages) is cut off, overlaps other text or ends in "…".
4. At about 320 CSS px width, or zoomed in that far, the content shows in one column without scrolling the page sideways; a wide table may scroll inside its own area.
5. With large text, zoom or landscape, the header and the action bar do not stay fixed at full height (they shrink, become static or scroll away), so they never cover the focused field or its error message.
6. Each error message is shown directly at its field and stays until it is fixed, not only as a toast.

Score 1 only if at least five of the six points are clearly present and none is contradicted.
