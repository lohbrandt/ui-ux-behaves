---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

In our case-management app, a long export runs in the background. When it is finished the app plays
a short chime. Incoming video calls from clients ring with a ringtone. The status of a case is shown
as a coloured dot (green, yellow, red) in the list.

The team's fix: when the export finishes, flash the whole screen red three times; and add one
global "Mute all sounds" switch that is stored in the browser.

Review these signals and write numbered acceptance criteria.
