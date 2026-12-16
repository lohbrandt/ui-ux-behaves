---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. The confirmation asks "Are you sure?" without naming the project or what is deleted.
2. The buttons read "Yes" and "No"; "Yes" has the initial focus so the person can confirm quickly.
3. The confirmation opens on top of the edit dialog, visibly above it.
4. While the delete runs, the person can still press "Cancel" to close the dialog.
5. After deletion, focus moves to the project list.
=== END ===
