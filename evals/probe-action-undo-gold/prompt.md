---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. Archiving runs immediately when the person clicks "Archive"; there is no confirmation dialog, because archiving is reversible and frequent.
2. A message names the task: "Task 'Call Anna Weber' archived."
3. The message offers "Undo" and a link "View archive"; it stays until the person closes it.
4. The message is announced in a polite live region, does not take focus, stays visible while hovered or focused, has a close button and can be reached by keyboard.
5. After archiving, focus moves to the next task in the list (or the previous one if it was the last); it is never lost.
=== END ===
