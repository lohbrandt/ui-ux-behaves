---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our app sends formal letters to clients. After clicking "Send letter", the button stays as it is
for up to ten seconds; some people click it again and the client receives two letters. When
sending fails, a red banner says "Exception: SMTP 421 – operation failed" and the letter text the
person wrote is gone.

Product also wants an "Undo" link on the success message, "like in mail apps". Our backend hands
the letter to the postal service's API as soon as the request arrives; it cannot be recalled.

Specify the sending behaviour, the success and the failure case. Numbered acceptance criteria.
