---
type: llm
weight: 1
---

A successful response meets all of these:

1. While sending, the submit button shows progress (for example "Submitting …") and a second click has no effect, so no duplicate application is created.
2. On success the message is specific (names the application/permit) and offers the next sensible step; no modal "Success" dialog with only OK.
3. On failure all input stays in the form; nothing is cleared.
4. The failure message gives the reason in the user's language (no bare "Error 500") and offers "Try again".
5. Success and failure are announced to screen readers (live region) without stealing focus away from a sensible place, and the button stays reachable on narrow screens and above the on-screen keyboard.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
