---
type: llm
weight: 1
---

A successful response meets all of these:

1. Saving shows a small status in place ("Saving …" → "Saved 10:42"); the page is not locked.
2. Success is inline or a toast, not modal; it disappears on its own (toasts at least about 10 s, pausable, closable).
3. The size-limit warning is shown inline at the document with a way out (for example what to do to reduce size).
4. A save error is shown inline at the object with a short title, what happened in plain words, a way out ("Try again") and the statement that the input is kept; it does not disappear on its own.
5. Status and success use a polite live region; only an error that needs immediate action is assertive; no message takes focus.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
