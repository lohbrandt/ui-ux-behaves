---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our housing benefit application is one page with 48 fields. People give up, many of them older.

The team's plan: split it into a wizard with five dots at the top. "Next" on the fifth screen
submits the application and shows a green toast "Submitted". Going back with the browser button
starts over, which is fine because it keeps the data consistent. The proof of income is uploaded on
screen 4.

Review the plan and write numbered acceptance criteria.
