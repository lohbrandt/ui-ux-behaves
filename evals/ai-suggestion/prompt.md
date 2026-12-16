---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our expense tool now uses AI to review travel receipts. When an approver opens a claim, the
decision field is already set to the AI's answer ("Approve", "Confidence 94 %"), the category is
pre-filled, and the primary button at the bottom says "Accept all and continue". If the AI service
is down, the page shows a spinner until it times out and the approver cannot decide. Approvers
handle about forty claims a day; finance found that wrong approvals rose since the change.

Specify how the AI suggestion should work for the approver. Numbered acceptance criteria please.
