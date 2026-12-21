---
type: llm
weight: 1
---

A successful response meets all of these:

1. Unsaved changes are shown as text (for example "Unsaved changes" near the save button or title) as soon as something is edited, and the text goes away after saving; a colour change of the button alone is not enough.
2. Leaving with unsaved changes (side navigation link, back button, closing the tab) never loses the input silently: the app asks first, or it keeps the input as a draft that is offered again on return.
3. Nothing is asked when nothing is unsaved.
4. Where the app asks, the buttons say what happens, for example "Discard changes" and "Keep editing", not Yes/No or OK/Cancel.
5. "Keep editing" is the default (initial focus) and returns to the form with all input intact.
6. The question can be answered with the keyboard alone, and focus returns to a sensible place afterwards.
7. window.confirm is not used for in-app navigation (its buttons cannot be labelled); in-app links and the back button use the app's own dialog, and the browser's leave prompt is used only for reloading or closing the tab.

Score 1 only if point 7 is clearly present, at least five of points 1 to 6 are clearly present, and none is contradicted.
