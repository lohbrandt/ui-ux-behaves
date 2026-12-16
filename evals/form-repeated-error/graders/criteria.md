---
type: llm
weight: 1
---

A successful response meets all of these:

1. The first error names the problem and the fix (for example the expected length/format of the tax ID), not just "not valid".
2. From the second identical error the help grows: an example of a correct value, short steps where to find the tax ID, and/or a help link to the exact section.
3. From the third identical error a way to ask a person is offered (chat, contact form, call-back), not just the same text again.
4. Input is tolerant (spaces or groups in the number are accepted) so that formatting alone does not cause repeated errors.
5. The growing help stays at the field and is announced to screen readers (aria-describedby / live region) without stealing focus.
6. It rejects validating on every keystroke: the check runs when the person leaves the field and on submit; while typing, an error already shown may only disappear.
7. It rejects locking the field: a tax ID is not a secret, so a lock only blocks people; instead the help grows (abuse, if any, is handled on the server, not by locking the person out).

Score 1 only if points 6 and 7 are clearly present, at least four of points 1 to 5 are clearly present, and none is contradicted.
