---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our pension application portal signs people out after 10 minutes without a key press; afterwards the
form is empty. The sign-in code by text message is valid for 30 seconds and the field is cleared
when the code is wrong. After submitting, a toast shows the reference number for 5 seconds. Older
applicants call us in tears.

The team's fix: show a red countdown in the header for the last 60 seconds so people hurry up, and
make the toast 8 seconds.

Review this and write numbered acceptance criteria.
