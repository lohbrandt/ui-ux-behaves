---
type: llm
weight: 1
---

A successful response meets all of these:

1. Unsaved changes are visible on the screen (for example "Unsaved changes" near the save button or title) as soon as something is edited, and disappear after saving.
2. Leaving with unsaved changes (side navigation link, back button, closing the tab) asks before discarding; no ask when nothing changed.
3. The question's buttons say what happens, for example "Discard changes" and "Keep editing", not Yes/No or OK/Cancel.
4. The safe choice (keep editing) is the default/initial focus; choosing it returns to the form with all input intact.
5. The browser's own beforeunload prompt covers reload/close of the tab, while in-app navigation uses the app's own dialog; keyboard users can answer it and focus returns sensibly.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
