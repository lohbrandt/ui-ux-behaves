---
type: llm
weight: 1
---

A successful response meets all of these:

1. The confirmation title is a question naming the object ("Delete project 'Harbour 2027'?"), and the text states the consequence with counts/names (for example 12 tasks, 40 files).
2. Buttons are "Delete project" / "Cancel", not Yes/No; the safe action has initial focus; role alertdialog with the consequence as description.
3. The follow-up dialog is allowed here because it is a delete from a dialog, and it sits visibly on top of the edit dialog (never underneath); no deeper nesting.
4. While deleting, the dialog cannot be closed, the delete button shows progress, and Cancel does not appear to work while the delete still runs.
5. After deletion, focus goes to a sensible place (the list or neighbouring item) and the result is announced; a failure stays inside the dialog.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
