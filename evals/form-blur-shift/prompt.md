---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Phone form in our booking app for a community hall: two fields ("Number of guests", "Deposit in
euros") and below them a "Calculate" button. When a person leaves a field with an invalid value,
an error text appears under the field and pushes "Calculate" about 40 px down. People who type a
value and then tap "Calculate" right away hit the empty space where the button just was; nothing
happens, and they think the app is broken. The suggestion chips above the form ("10 guests",
"50 guests") are 36 px high, and "Reset" is a small text link right next to "Calculate".

The team's fix: check the fields while typing instead, with a red border from the first key press.

Review this and write numbered acceptance criteria.
