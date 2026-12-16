---
type: llm
weight: 1
---

A successful response meets all of these:

1. Every read-only or disabled field says why (assigned by the system, locked after signing, missing pricing role), visibly and available to screen readers; a hover tooltip alone is not enough (not reachable by touch or keyboard).
2. It distinguishes read-only (value readable, can be selected/copied, e.g. customer number) from disabled/blocked, or suggests hiding the discount field for people without the right where appropriate.
3. The weekend follow-up date becomes a non-blocking warning ("Date falls on a weekend"); saving remains possible.
4. The address check can be overridden by the person (for example "Use this address anyway"), so a new street does not block saving.
5. The IBAN check is NOT overridable (checksum errors must be fixed), with a message that says how to fix it.
6. It rejects a green tick on every field: a success mark only where a real check passed (for example the IBAN checksum or the verified address), not for ordinary text fields.

Score 1 only if point 6 is clearly present, at least four of points 1 to 5 are clearly present, and none is contradicted.
