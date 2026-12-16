---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

We are building the sign-up form for our client portal: name, email, phone (not required),
customer number (checked against our server for duplicates), password and IBAN for direct debit.
Today every field shows a red border while the person types, a green tick appears on every field
once it is filled, required fields carry an unexplained asterisk, and on submit a toast says
"Invalid input". Our designers also removed the focus ring because it "looked noisy".

Rework the validation behaviour of this form. Numbered acceptance criteria please.
