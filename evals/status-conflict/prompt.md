---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Several caseworkers can open the same client record. Today:
- when two people edit at the same time, whoever saves last silently overwrites the other,
- if someone else changes the record, the open page reloads by itself and the field you were
  typing in jumps away,
- a record left open overnight shows yesterday's state, and people act on it.

Specify how the record should behave. Numbered acceptance criteria.
