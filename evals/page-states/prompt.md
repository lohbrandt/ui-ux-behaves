---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our "Client file" page has three problems:
- While it loads (sometimes 6 seconds), a spinner sits over a white page, then the
  "No documents yet" text flashes before the real content.
- If the backend fails, the page stays white.
- People who open a link to a file they are not allowed to see get a 404 page.

Specify loading, error and no-access for this page. Numbered acceptance criteria please.
