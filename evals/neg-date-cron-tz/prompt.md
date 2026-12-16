---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

A Python cron job must run every day at 02:30 Europe/Berlin time and process the records of the
previous calendar day. On the daylight-saving switch days it either runs twice or skips a day.
Explain why, and rewrite the scheduling and the "previous day" computation with `zoneinfo` so it
is correct all year. No user interface is involved.
