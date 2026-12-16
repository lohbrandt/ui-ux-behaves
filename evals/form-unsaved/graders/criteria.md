---
type: llm
weight: 1
---

A successful response meets all of these:

1. Unsaved changes are visible on the screen as text (for example "Unsaved changes" near the save button or title) as soon as something is edited, and disappear after saving; a colour change of the button alone is not enough.
2. Leaving with unsaved changes (side navigation link, back button, closing the tab) asks before discarding; no ask when nothing changed.
3. The question's buttons say what happens, for example "Discard changes" and "Keep editing", not Yes/No or OK/Cancel.
4. The safe choice (keep editing) is the default/initial focus; choosing it returns to the form with all input intact.
5. Keyboard users can answer the question and focus returns sensibly afterwards.
6. It rejects window.confirm for in-app navigation (its buttons cannot be labelled): in-app links and back use the app's own dialog; the browser's beforeunload prompt is used only for reloading or closing the tab.

Score 1 only if point 6 is clearly present, at least four of points 1 to 5 are clearly present, and none is contradicted.
