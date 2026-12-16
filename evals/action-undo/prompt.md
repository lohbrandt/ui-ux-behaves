---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

In our task manager, archiving a task opens a dialog "Are you sure you want to archive this task?"
with Yes/No. After "Yes", a grey toast "Action completed" appears for two seconds. Archiving is
fully reversible (archived tasks can be restored), and people archive dozens of tasks a day, so
the dialog annoys everyone.

Redesign the archive action. Numbered acceptance criteria please.
