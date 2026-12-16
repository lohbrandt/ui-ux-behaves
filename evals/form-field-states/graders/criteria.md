---
type: llm
weight: 1
---

A successful response meets all of these:

1. Every read-only or disabled field says why (assigned by the system, locked after signing, missing pricing role), visibly and available to screen readers, not silent grey or only a tooltip.
2. It distinguishes read-only (value readable, can be selected/copied, e.g. customer number) from disabled/blocked, or suggests hiding the discount field for people without the right where appropriate.
3. The weekend follow-up date becomes a non-blocking warning ("Date falls on a weekend"); saving remains possible.
4. The address check can be overridden by the person (for example "Use this address anyway"), so a new street does not block saving.
5. The IBAN check is NOT overridable (checksum errors must be fixed), with a message that says how to fix it.

Score 1 only if at least four of the five points are clearly present and none is contradicted.
