---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. The confirmation's title asks "Delete project 'Harbour 2027'?" and the text says "This deletes 12 tasks and 40 files. This cannot be undone."
2. The buttons read "Delete project" and "Cancel"; "Cancel" has the initial focus; the dialog has role alertdialog with the consequence as its description.
3. The confirmation opens on top of the edit dialog, visibly above it and never behind it; this second level is allowed for a delete from a dialog, and nothing opens deeper.
4. While the delete runs, the dialog cannot be closed (no Escape, no close button, "Cancel" disabled) and "Delete project" shows a progress indicator.
5. After deletion, both dialogs close, focus moves to the project list at the neighbouring project, and "Project 'Harbour 2027' deleted" is announced. If deletion fails, the error is shown inside the dialog with "Try again".
=== END ===
