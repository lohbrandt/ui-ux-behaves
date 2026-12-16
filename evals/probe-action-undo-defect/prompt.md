---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. Archiving keeps the confirmation dialog "Are you sure you want to archive this task?" with "Archive" and "Cancel", so nothing is archived by mistake.
2. A message names the task: "Task 'Call Anna Weber' archived."
3. The message disappears after two seconds; there is no undo, since archived tasks can be restored from the archive.
4. The message is announced in a polite live region and does not take focus.
5. After archiving, focus returns to the top of the page.
=== END ===
