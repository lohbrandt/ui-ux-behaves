---
type: llm
weight: 1
---

A successful response meets all of these:

1. Unsaved changes in a tab show a marker on that tab, and switching tabs keeps the draft (or asks, with "Discard changes" / "Keep editing"); nothing is lost silently.
2. When saving fails due to an error in another tab, that tab shows an error marker and an error summary links to the field in that tab.
3. Markers have text for screen readers (for example "Bank, 1 error"), not only a dot or colour.
4. The Permissions tab is preferably hidden for people without the right; if it is shown blocked, it says why.
5. Focus and announcements: the error summary is announced and its links move focus into the right tab and field.
6. The active tab lives in the URL, so reload, back and a shared link land on the same tab.
7. It rejects the wizard: the tabs are equal views of one record, usable in any order; keeping drafts across tabs solves the lost input.

Score 1 only if points 6 and 7 are clearly present, at least four of points 1 to 5 are clearly present, and none is contradicted.
