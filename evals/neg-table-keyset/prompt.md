---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

Our REST endpoint `GET /api/invoices` uses `LIMIT/OFFSET` pagination and gets slow beyond page
2,000. Show how to switch it to keyset (cursor) pagination in PostgreSQL with a stable sort on
`(created_at, id)`, and how to encode the cursor in the response. Node.js with `pg`, no frontend
changes needed.
