---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

On our "Monthly payroll" page there is a button "Release payroll". Today it is greyed out in two
situations, both without any explanation:
1. The person does not have the payroll-release permission at all.
2. The person has the permission, but two time sheets of the month are still unapproved.
Users file tickets asking why the button "does not work". A developer suggests showing the reason
only in a tooltip.

Specify how the button should behave. Numbered acceptance criteria.
