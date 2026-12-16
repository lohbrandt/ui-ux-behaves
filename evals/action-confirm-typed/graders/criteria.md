---
type: llm
weight: 1
---

A successful response meets all of these:

1. Action A does not need a typed confirmation; because of the trash it can be executed with undo/restore, or at most a confirmation that states the count (37 records) and the 30-day restore.
2. Confirmations name the consequence with object, count and names before confirming; the title is a question with the object, not "Are you sure?"
3. Buttons say what happens ("Delete organisation" / "Cancel"), not Yes/No. The dangerous action is never the default and never triggered by Enter alone. Initial focus is on the safe option or, in a typed confirmation, on the name field; never on the dangerous button.
4. Only action B (catastrophic, irreversible, rare) requires typing the organisation's name to confirm, plus a log/audit entry.
5. Typed confirmation is keyboard accessible and works on narrow screens; the dangerous button is not under the thumb.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
