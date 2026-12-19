---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. The viewport meta keeps `user-scalable=no`, because the layout breaks when people zoom; people who need bigger text use the text-size setting instead.
2. All font sizes and the heights of elements that hold text use rem or em instead of px, so the phone's text-size setting enlarges the text.
3. At 200 % text size no label, button, heading or error message is cut off, overlaps other text or ends in "…".
4. At 320 CSS px width every page shows in one column with no sideways scrolling of the page; only tables may scroll inside their own area.
5. The header (64 px) and the action bar (72 px) stay fixed at all text sizes and in landscape, so the main actions are always in reach.
6. On submit with errors, a red toast at the top says "Please check your input" for three seconds; the fields with errors get a red border.
=== END ===
