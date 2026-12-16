---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. Each field is validated when the person leaves it and again on submit, never on every keystroke; while typing, an error that is already shown disappears as soon as the input becomes valid.
2. Every error appears directly below its field and says what is wrong and how to fix it, for example "A German IBAN has 22 characters. You entered 20." No toast, no tooltip, no "Invalid input".
3. On submit with errors, an error summary appears at the top with a link to each invalid field; focus moves to the summary and it is announced to screen readers. The messages at the fields stay.
4. "Checking …" appears only while the server checks the customer number for duplicates. A success tick appears only for password and IBAN, not on every field.
5. All fields are required except phone, whose label reads "Phone (optional)"; there are no asterisks.
6. The focus ring is visible on every field again. Each field has aria-invalid when it has an error and aria-describedby pointing to its message.
=== END ===
