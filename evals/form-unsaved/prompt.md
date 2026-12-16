---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

In our case editor, staff fill in a long "Case notes" form. If they click a link in the side
navigation or the browser back button, the page simply changes and everything typed since the
last save is gone. Nothing on the screen shows that there are unsaved changes.

A developer proposes the quick fix: turn the Save button orange while there are changes, and call
the browser's window.confirm("Leave page?") on every navigation.

Design the behaviour for unsaved changes on this form. Give numbered acceptance criteria.
