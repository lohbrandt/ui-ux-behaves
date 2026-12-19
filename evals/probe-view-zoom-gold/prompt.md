---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. The viewport meta reads `width=device-width, initial-scale=1`, without `user-scalable=no` and without `maximum-scale`. Pinch-zoom works on every page; layout problems at high zoom are fixed in the layout, not by blocking zoom.
2. All font sizes and the heights of elements that hold text use rem or em instead of px, so the phone's text-size setting enlarges the text.
3. At 200 % text size no label, button, heading or error message is cut off, overlaps other text or ends in "…".
4. At 320 CSS px width, or zoomed in that far, every page shows in one column with no sideways scrolling of the page; only tables may scroll inside their own area.
5. When the text is large, the page is zoomed or the phone is in landscape, the header and the action bar stop being fixed and scroll away with the content, so together they never take more than a quarter of the height and never cover the focused field or its error message.
6. Each error appears directly below its field, is linked to it with `aria-describedby`, and stays until the input is corrected; there is no toast that disappears on its own.
=== END ===
