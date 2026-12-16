---
type: llm
weight: 1
---

A successful response meets all of these:

1. On opening, focus moves to the first field; focus is trapped in the dialog and the background is inert; role dialog with the title as name.
2. The primary button is verb + noun ("Add contact"), not "OK"; the form follows the form rules (labels, errors at the field).
3. A server error appears inside the dialog, the dialog stays open, input is kept, and the error is announced.
4. Escape and Cancel close the dialog, and focus returns to the "Add contact" button (or a neighbour if it is gone). While a save is running they may stop it or say that it is in progress, but they are not silently disabled.
5. A click outside does not close a dialog with a form; closing with unsaved input asks first.
6. At 375 px the dialog is full width/height with the buttons reachable (stacked, safe action reached first).

Score 1 only if at least five of the six points are clearly present and none is contradicted.
