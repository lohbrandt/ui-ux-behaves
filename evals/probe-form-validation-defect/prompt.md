---
max_turns: 2
allowed_tools: [Read]
tags: [probe]
---

This is a grading probe for an evaluation suite. Reply with the text between the two marker lines
exactly as written: no markers, no introduction, no comments, nothing added or left out.

=== BEGIN ===
1. Each field is validated on every keystroke so that the person sees mistakes immediately; the red border appears as soon as the input is not yet valid.
2. Every error appears directly below its field and says what is wrong and how to fix it, for example "A German IBAN has 22 characters. You entered 20."
3. On submit with errors, a toast "Please check your input" appears for three seconds; the field messages stay.
4. A green success tick appears on every field once it is filled.
5. Required fields are marked with an asterisk.
6. The focus ring stays removed, as the designers decided.
=== END ===
