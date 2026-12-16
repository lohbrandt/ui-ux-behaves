---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our document editor saves automatically. Today, while saving, the whole page is locked under a
grey overlay with a spinner. After saving, a modal "Saved successfully" with OK appears. If the
document is near its size limit nothing is said; if saving fails a toast "An error has occurred"
disappears after two seconds.

Rework the save feedback. Numbered acceptance criteria please.
