---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

In our benefits application, the field "Tax ID" fails very often. Our logs show people trying the
same wrong value three, four, five times; each time they get exactly the same message "Tax ID is
not valid". Many give up and call the hotline.

What should the field do when someone keeps failing? Numbered acceptance criteria please.
