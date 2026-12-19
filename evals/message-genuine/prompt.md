---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our municipal utility's customer portal sends emails like "Action required: your account will be
restricted within 24 hours. Sign in now" with a big sign-in button. Texts come from changing sender
names. Customers can change the bank account for refunds online; the change applies at once and a
confirmation goes to the email address on the account (which can be changed in the same session).
Fraudsters copy our emails, and several older customers lost money.

The team's fix: add a paragraph "How to recognise phishing" to the footer of every email and a
quiz in the portal.

Review this and write numbered acceptance criteria for our notifications and the bank-detail change.
