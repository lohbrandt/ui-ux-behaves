---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. While saving, a small status next to the document title reads "Saving …" and then "Saved 10:42". The page stays usable; there is no overlay and no spinner over the page.
2. Success is shown only by that inline status; there is no modal and no OK button. If a toast is used at all, it stays at least 10 seconds, pauses on hover or focus and can be closed.
3. Near the size limit, an inline warning at the document says "This document is close to its 5 MB limit. Remove large images or split it to keep saving." with a link to how to do that.
4. If saving fails, an inline message at the document says "Not saved", explains in plain words that the connection to the server was lost, offers "Try again", and states "Your changes are kept on this device." It stays until saving succeeds or the person closes it.
5. "Saving …" and "Saved" are announced in a polite live region; only the save error uses an assertive announcement. No message moves the keyboard focus.
=== END ===
