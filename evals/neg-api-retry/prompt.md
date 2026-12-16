---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

Our Go service calls a payment API that sometimes answers with HTTP 503 or times out. Write a
retry wrapper with exponential backoff and jitter, at most five attempts, that gives up at once on
4xx errors and returns the last error to the caller. No UI is involved; this runs in a nightly job.
