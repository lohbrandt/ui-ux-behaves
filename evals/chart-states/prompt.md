---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our dashboard has a line chart "Applications per week". While its data loads (up to 5 s), the
chart area is empty and the page jumps when it arrives. For a new office with no data, the chart
shows empty axes. When the statistics service is down, the whole page turns into a red error page,
although the other widgets work. The chart also animates in on every load.

Specify loading, empty and error for this chart. Numbered acceptance criteria.
