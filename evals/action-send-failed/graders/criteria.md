---
type: llm
weight: 1
---

A successful response meets all of these:

1. While sending, the button shows progress ("Sending …") and a second click has no effect, so no duplicate letter.
2. On failure it says in plain words what happened, without technical codes like SMTP 421 and without blaming the person.
3. The failure message says what is kept (the letter text/draft is still there) and what works now.
4. It offers "Try again" (and, where it fits, another way forward).
5. The failure is announced to screen readers and focus is placed sensibly; it does not disappear on its own.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
