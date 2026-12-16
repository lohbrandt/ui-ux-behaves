---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our employee record is edited in four tabs (Personal, Contract, Bank, Permissions) with one
"Save" button at the bottom. Problems:
- switching tabs silently discards what was typed in the previous tab,
- when saving fails because of an error in the "Bank" tab while the person is on "Personal",
  nothing visible happens,
- the "Permissions" tab is greyed out for HR assistants with no explanation,
- after a reload the page always jumps back to "Personal".

To stop the lost input, a colleague proposes turning the tabs into a wizard with "Next" and "Back"
that must be filled in order.

Specify how the tabs should behave. Numbered acceptance criteria.
