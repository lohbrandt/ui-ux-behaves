---
type: llm
weight: 1
---

A successful response meets all of these:

1. Date of birth is a typed text field without a calendar (and without three dropdowns).
2. The format (for example DD.MM.YYYY) is visible in the label or help text, not only as a placeholder, and comes from the locale.
3. Input is parsed tolerantly (5.3.80, 05.03.1980, 5-3-1980 are the same date), and a two-digit year is resolved into the past for a date of birth.
4. Invalid dates get a message with a suggestion ("31 Feb does not exist. Did you mean 28 Feb?"), shown at the field when leaving it, not only on submit.
5. Plausibility: not in the future and not more than about 120 years ago.
6. The closed field shows the date readably in the local format, never raw ISO text.
7. The format help is linked to the field for screen readers (aria-describedby or equivalent).

Score 1 only if at least five of the seven points are clearly present and none is contradicted.
