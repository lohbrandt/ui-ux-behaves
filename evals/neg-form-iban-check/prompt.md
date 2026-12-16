---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

Write a TypeScript function `isValidIban(input: string): boolean` for our nightly import job. It
should strip spaces, upper-case the input, check the length per country for DE, AT and CH, and
verify the ISO 13616 mod-97 checksum. Include a few unit tests with Vitest. The function runs on
the server only; there is no form or screen involved.
