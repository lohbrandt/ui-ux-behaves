---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

In our grants system, a caseworker can "Close case". If the case still has an unpaid instalment,
closing it cancels that payment; people only find out weeks later when the client complains.
Product suggests a big modal "Are you sure?" every time someone closes a case. Most cases have
no open payments at all.

How should the app warn here without annoying everyone? Numbered acceptance criteria.
