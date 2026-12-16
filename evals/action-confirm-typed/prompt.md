---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

We have two dangerous actions:
A) "Delete 37 selected client records" from the client list (records go to a trash bin and can
   be restored for 30 days).
B) "Permanently delete organisation 'Nordhaven Care'", which wipes all data of a customer
   organisation and cannot be undone.
Today both use the same dialog: "Are you sure?" with "Yes" / "No", and "Yes" has initial focus.

Design the confirmation for each. Numbered acceptance criteria.
