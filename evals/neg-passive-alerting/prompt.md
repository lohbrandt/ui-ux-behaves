---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

Our backend logs about 40,000 errors a day and on-call gets paged for most of them. Propose an
alerting policy for Prometheus and Alertmanager: which error rates should page, which should only
open a ticket, sensible thresholds and `for:` durations, and how to group and silence alerts during
a deployment. Give example alert rules in YAML.
