---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our ordering app for a community food bank runs mostly on phones, and many of the volunteers are
older. Every message at the bottom of the screen disappears after 10 seconds: "Item deleted" with
an "Undo" button, "Added to your list" with "Open list", and a plain "Saved". Volunteers who read
slowly tell us the Undo was gone before they found it, and the deleted item was lost. While it is
shown, the message also sits on top of the "Send order" button.

The team's fix: let every message stay for 20 seconds instead of 10.

Review this and write numbered acceptance criteria.
