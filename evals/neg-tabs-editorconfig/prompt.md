---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

Half of our repository is indented with tabs and half with spaces, and every pull request has noisy
whitespace diffs. Set up `.editorconfig`, Prettier and a pre-commit hook so that TypeScript uses
two spaces, Makefiles keep tabs, and Go files are left to `gofmt`. How do we reformat the existing
files without breaking `git blame`?
