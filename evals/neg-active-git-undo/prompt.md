---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

I pushed a commit to our shared `main` branch that deleted a config file by mistake. Two colleagues
have already pulled. What is the safest way to undo it with git without rewriting history, and how
do I delete the stale remote branch `fix/old-config` afterwards?
