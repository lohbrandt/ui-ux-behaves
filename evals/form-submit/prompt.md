---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our "Apply for a parking permit" form has 14 fields. When the person presses "Submit", nothing
visible happens for about four seconds; some people click again and create two applications. If
the server fails, the page reloads with an empty form and the message "Error 500". If it works,
a dialog says "Success" with an OK button.

To reduce errors, the team also wants to keep "Submit" disabled until all 14 fields are valid.

Specify what should happen from pressing "Submit" to the end, for success and failure. Numbered
acceptance criteria.
