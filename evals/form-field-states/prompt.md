---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Review this customer edit form and tell us what to change, with numbered acceptance criteria:
- "Customer number" and "Contract start" are shown greyed out; nobody knows why (the number is
  assigned by the system, the contract start is locked once the contract is signed).
- "Discount" is greyed out for team members without the pricing role, again without explanation.
- "Follow-up date" rejects weekends with a red error and saving is blocked.
- The address check against our postal database sometimes fails for new streets, and then the
  person cannot save at all. The same strict check is used for the IBAN field.

The designer also proposes a green tick next to every field once it is filled in correctly,
"so people feel confident", and an info icon with a hover tooltip to explain the greyed-out fields.
