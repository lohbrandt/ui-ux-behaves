---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our online banking sign-up sends the verification code by an automated voice call. If people get
stuck, the error page says "Please call our hotline". Bots are blocked with an image CAPTCHA that has an
audio alternative.

The team's fix: after a voice call has failed three times, offer "Send code by text message instead",
and add a contact form under the hotline number. The form goes to a back-office queue that is
answered within five working days; the page does not say so.

Review this for people who are deaf or blind and write numbered acceptance criteria.
