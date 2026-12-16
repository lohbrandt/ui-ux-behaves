---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our client intake form asks for the date of birth with three dropdowns (day, month, year; the
year list starts at 2026 and scrolls down to 1900). People also type dates like "5.3.80" into a
free-text field elsewhere, which then fails. Invalid dates such as 31.02.1985 are only rejected
after submitting, with "Invalid date".

Specify the date-of-birth field. Numbered acceptance criteria please.
