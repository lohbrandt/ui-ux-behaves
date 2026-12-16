---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

On our contacts list, "Add contact" opens a modal with five fields and the buttons "OK" and
"Cancel". When it opens, focus stays on the page behind it. If the server rejects the contact
(duplicate email), the modal closes and a toast shows the error, and the input is gone. After
closing, keyboard focus lands at the top of the page. Clicking outside the modal closes it too.

Specify the dialog behaviour. Numbered acceptance criteria please.
