---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our "Edit project" dialog has a "Delete project" button. Pressing it opens a second dialog
"Are you sure?" with "Yes" / "No", but it sometimes appears behind the first one. While the delete
runs (several seconds), people can still press "Cancel" in the dialog, and the project is deleted
anyway.

Specify the delete confirmation from within the edit dialog. Numbered acceptance criteria.
