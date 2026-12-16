---
type: llm
weight: 1
---

A successful response meets all of these:

1. Pinch-zoom is allowed again (no user-scalable=no / maximum-scale=1).
2. Text uses relative units and follows the browser or system text size; at 200 % nothing is cut off or overlaps (WCAG 1.4.4).
3. At 400 % zoom / 320 CSS px the content reflows into one column without horizontal scrolling (WCAG 1.4.10).
4. Fixed header and action bar shrink or scroll away when zoomed so they do not cover the content; error messages stay next to their field.
5. Contrast meets 4.5 : 1 for text (3 : 1 for large text and control borders), and system settings such as dark mode or increased contrast are respected.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
