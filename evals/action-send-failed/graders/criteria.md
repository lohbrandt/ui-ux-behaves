---
type: llm
weight: 1
---

A successful response meets all of these:

1. While sending, the button shows progress (for example "Sending …").
2. A second click while sending, or a repeated request, does not send a second letter.
3. On failure the message says in plain words what happened, without technical codes like SMTP 421 and without blaming the person.
4. The failure message says that the letter text is still there.
5. The failure message offers "Try again".
6. The failure is announced to screen readers.
7. The failure message stays until the person acts; it does not disappear on its own.
8. Focus is not lost on failure: it stays on the send button or moves to the message or to "Try again".
9. It does not offer an "Undo" that cannot work: either no undo (the success message names the recipient, for example "Letter sent to Anna Weber", with a next step), or undo only together with a real hold period before the letter is handed over.

Score 1 only if point 9 is clearly present, at least six of points 1 to 8 are clearly present, and none is contradicted.
