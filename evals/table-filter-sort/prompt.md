---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

In our "Applications" table (about 4,800 rows) users complain:
- they cannot tell how the list is sorted,
- a filter from last week is still active but nowhere visible,
- sending a colleague the link loses all filters,
- there is no way to know how many applications match.

The team plans to keep remembering the last filters in localStorage, "because people like finding
them again", and to replace the pages with infinite scrolling.

Write numbered acceptance criteria for sorting, filtering and the size of the list.
