---
name: ui-ux-active
description: User-triggered actions. Use when a button, action, or menu item is planned or
  reviewed—especially when data is deleted, overwritten, sent, submitted, or locked, or when
  confirmation, undo, trash, warnings, or permissions are involved, when "Are you sure?"
  dialogs are flagged, or when an AI suggests a decision or value that people accept or reject, or when
  a relative, friend or carer helps someone with their account (helper access, acting on behalf,
  shared passwords), or when something is locked, restricted or switched off for safety, security,
  privacy or rules (account lockout, read-only mode, app or device permissions, kiosk and company
  devices, parental controls, maintenance mode).
---

# Actions (active) and "Warn, but Recover"

Friction increases with **consequence, scope, and irreversibility**. Each action ends with a
result, a way back, and a next step (forgiveness pattern, peak-end principle).

## Buttons

| Key | Rule |
|---|---|
| `action.primary` | One per area, verb + noun ("Create record"), never "OK". Area = a page or component including the children it renders, a dialog, a side panel, a tab, a table with its toolbar, a section with its own save; a parent inherits its children's primary actions, mutually exclusive branches count once |
| `action.secondary` | Cancel, alternatives; placed before the primary action |
| `action.danger` | Separate from everyday actions, at the bottom of the menu; never default, never on Enter |
| `action.pending` | Button shows progress; a second click has no effect |
| `action.hidden` | No permission → hide. Frontend permissions are convenience only; the backend always checks |
| `action.blocked` | Blocked by state → hint with a way out (state, action, button to resolve, "How it works"); the button points to it via `aria-describedby` |

## Warn, but Recover

Sequence: `action.warn` (early) → `action.notice` (inline) → `action.warn` (escalated) →
`action.confirm` → `action.success` + `action.undo`. **Routine actions skip everything up to
`action.success`.**

Decision, top to bottom, the first "yes" wins:

| Question | Yes → |
|---|---|
| 1. Reversible? | Execute immediately, `action.undo` (the message with Undo stays until it is closed, `time.ownPace`) |
| 2. Still referenced (other records, documents, links)? | `action.deactivate`: offer only "Deactivate"; "Delete" appears only when nothing points to it any more |
| 3. Can it be cushioned? | Trash with a retention period, versions, audit log; then as 1 |
| 4. Would a mistake be serious? | `action.confirm`: consequence with object, count, names **before** confirming |
| 5. Worst case catastrophic and rare (delete permanently, send to an external office)? | Multi-layered: confirmation + log; `action.confirmTyped` (type the name) only here |

**`action.deactivate` in detail** (question 2):

- While anything still points to the object, the menu offers only "Deactivate …"; no greyed-out
  "Delete". Next to it, visible on screen (not only in a tooltip), the reason with the count and a
  link to the references: "Used in 312 bookings and 3 reports. Show where it is used".
- Deactivated means: not offered for anything new; everything existing keeps working and keeps
  showing it, marked "(inactive)" in text.
- Deactivating is reversible, so it needs no confirmation; the success names the object and offers
  undo (`action.success`, `action.undo`).
- The way back is always there: "Reactivate …" on the inactive object, with its own specific
  confirmation ("Cost centre 4711 Marketing is active again.").
- "Delete" appears only when nothing points to it any more, and then follows questions 3 to 5. The
  backend checks the references again at delete time.

Also: frequent action → keep it light; user in flow (data entry, writing) → do not interrupt
with a modal. Do not add artificial waiting times.

**Rule:** protect catastrophic and hard-to-fix actions; provide a way back for everything that
is easily undone.

## `action.success` and `action.failed`

- Specific: "Letter sent to Anna Weber.", not "Action completed".
- Undo **and** the next sensible step as a button; offer undo only when it works reliably.
- A message with Undo or a next step stays until the person closes it or leaves the screen; no timer
  removes it, because for Undo there is no other way to do the same (`time.ownPace`). Only a bare
  confirmation without a button may leave on its own (`status.success`).
- While it runs: the button says what is happening ("Sending …"); a second click sends nothing twice.
- Failure: what is kept, what works now, "Try again"; without technical jargon or blame (`../ui-ux/references/helpful-feedback.md`).
  The failure is announced (live region) and stays until the next attempt; focus stays on the button or
  moves to "Try again", never to the start of the page.

In detail (four strategies, mistakes, measuring): `references/warn-but-recover.md`.

## AI suggestions

| Key | Rule | Trap |
|---|---|---|
| `ai.suggestion` | **For decisions that matter, the person forms their own view first; the AI suggestion follows and explains where it differs.** Where a wrong acceptance costs money, rights, health or trust (approve or reject, an amount, a category with consequences, a reply sent in the person's name), the suggestion is shown after the person has chosen or entered their own answer, or after one click on "Show AI suggestion". It then says where and why it differs from theirs ("Suggests 'Reject': the receipt date is after the trip"), and the person decides; accepting is an explicit action that can be undone. Routine, low-stakes suggestions (autocomplete, tags, wording) appear right away. It is a default, not a ban: a setting "Show AI suggestions right away" (off by default for decisions that matter) lets each person change it | The AI's answer pre-filled in the field as if it were the person's; "Accept all" as the primary action; an explanation that only justifies the AI ("Confidence 92 %") instead of naming the difference; no way to see the suggestion immediately for those who want it |

**Why:** people supported by AI tend to accept its suggestions even when they are wrong, and
explanations alone do not prevent this; they can even increase it. Asking the person to decide
first ("cognitive forcing") reduces this over-reliance (Buçinca, Malaya and Gajos, Harvard, CSCW
2021). Explanations that contrast the AI's choice with the person's likely reasoning improve the
person's own judgement without costing accuracy (Buçinca et al., Harvard, CHI 2025), and how much
support helps differs between people (Swaroop et al., Harvard, IUI 2025), which is why the person
can change the default. Sources in `../ui-ux/references/masters.md`, group 9.

**Always, whatever the timing:**
- Marked as an AI suggestion (label or icon with text), never indistinguishable from the person's
  own input or from verified data. Where it comes from, in plain words ("Based on the receipt and
  the travel policy"), one step away.
- Accepting, editing and rejecting are equal actions; nothing is applied by leaving the field,
  pressing Enter or saving the form. After accepting, "Undo" restores the person's value.
- If the AI is unavailable or unsure, the task still works by hand; the message says so inline
  ("No suggestion for this receipt. Choose a category yourself."), without blocking.
- The setting "Show AI suggestions right away" is reachable from the suggestion and in the personal
  settings, remembered per person on the server.

**Acceptance criteria** (adapt to the screen):

1. Given a decision that matters, the AI suggestion is hidden until the person has chosen or entered
   their own answer or pressed "Show AI suggestion"; nothing is pre-filled with it.
2. When shown, the suggestion is marked as AI, names its basis and, where it differs from the
   person's answer, says in one sentence where and why.
3. Accept, edit and reject are separate, equally visible actions; accepting is undoable and is
   recorded as the person's decision with the suggestion as its source.
4. Without a suggestion (AI unavailable or unsure) the person can complete the task by hand, and an
   inline message says so.
5. The suggestion appears in a polite live region without moving focus; its buttons have names that
   say what they do ("Use suggestion: category Travel").
6. Given the person switched on "Show AI suggestions right away", suggestions appear immediately for
   them, also after reloading and on another device; for everyone else the default holds.

## Protect the one thing at risk

| Key | Rule | Trap |
|---|---|---|
| `protect.scoped` | **Protect exactly the one thing at risk, not the whole thing.** When something has to be locked, restricted or switched off (for safety, security, privacy, rules or because of a state), first name the risk, then choose the smallest scope that stops it: one action instead of the account, one field or section instead of the form, one record instead of the table, one permission instead of the app, "while in use" or "once" instead of forever, an extra check or a waiting time on the critical action instead of a ban. Everything else stays usable, above all the person's own data and the ways out (sign-in, help, export, contact). The locked part stays visible and says why, until when and how to get it back (`action.blocked`). Wrong passwords or PINs slow the guessing down (growing waits, a second check, a self-service way back), they never lock the person out until someone else unlocks them. A feature that needs a permission asks for it when that feature is used; the rest of the product works without it. Where a lock has to reach wider for a while (an attack in progress, a legal hold), the product says so and narrows it again as soon as the reason ends. The narrow protection is the default; a person or an admin can widen or loosen it deliberately and sees what that covers. The backend enforces the same scope; the interface only shows it | The whole account frozen because one payment failed; a whole record read-only because another person edits one field; an app that will not start without camera or contacts access it needs for one feature; "Locked after 3 wrong attempts, call IT"; a company policy that disables the whole phone when only the camera matters; maintenance mode for the entire product while one module is updated; parental controls as all or nothing; a sticker over the whole phone when only the camera had to be covered |

**Why:** a Berlin club that does not want photos inside covers only the phone's camera with a
sticker; the phone still unlocks and works (field observation, December 2026). Security that costs
people more than it saves gets ignored or worked around (Adams and Sasse, UCL, CACM 1999; Herley,
Microsoft Research, NSPW 2009). Grant only what a task needs, and make protection easy to accept,
or people bypass it (Saltzer and Schroeder, MIT, Proceedings of the IEEE 1975: "least privilege",
"psychological acceptability"). People decide per data type and per purpose, not all or nothing,
and over 80 % wanted to block at least one single permission (Wijesekera et al., UC Berkeley and
UBC, USENIX Security 2015). NIST SP 800-63B §5.2.2 limits failed sign-ins by rate limiting and
asks for ways that keep the rightful person from being locked out. WCAG 2.2 success criterion 3.3.4
puts extra protection on the submissions that carry legal, financial or data risk, not on every
form. Apple's Stolen Device Protection adds Face ID and a waiting time only to a short list of
critical changes (passwords, Apple Account) away from familiar places, while the rest of the phone
works as usual.

**Acceptance criteria** (adapt to the screen):

1. Given a restriction, the specification names the risk and the one action, field, record or
   permission it covers; everything outside that scope is usable as before.
2. The restricted part stays visible, says why, until when and how to get it back, and offers a way
   on (`action.blocked`).
3. The person can always read and export their own data, get help and sign in, also while a
   restriction is active.
4. After repeated wrong sign-ins the waiting time grows and a second check or self-service reset is
   offered; nobody is locked out until another person unlocks them.
5. Given the reason for a wider lock ends, the scope narrows again without anyone having to ask.
6. The backend rejects the restricted action with the same scope; the rest of the API keeps working.

## Help from a trusted person

| Key | Rule | Trap |
|---|---|---|
| `help.trustedPerson` | **Helping needs no shared password.** Where people manage things that matter (money, health, contracts, applications, personal data), the person can invite someone they trust (family, a friend, a carer) as a helper with the helper's own sign-in. Three levels in plain words: "See" (read only), "Prepare" (fill in and set up; the person confirms whatever counts, on their own device, from a clear summary) and "Act for me" (everything the person can do, except changing the sign-in data and the list of helpers). "Prepare" is the default; the person chooses another level themselves. The person sees on their start page who has access; everything a helper does carries name and time in the history ("Entered by Anna Weber, 12 March"), and what counts is also sent to the person. Ending the access takes one action at any time; access can have an end date, and once a year the product asks whether it is still wanted. The helper sees on every page whom they are helping ("You are helping Erna Schmidt"). Adding a helper is itself a risky change (`message.genuine`, `ui-ux-passive`): confirmed on a contact way already on file, reversible, with a pause offered. The sign-in page points to it ("Does someone help you? Give them their own access"), and support talks to the helper once the person has said so. A legal representative (power of attorney, guardianship) is a separate route that the page names | Support that says "just give your daughter your password"; helper access as all or nothing; no trace of who did what; a helper who can lock the person out or add more helpers; access that never ends; a helper who looks like the account holder to the system; a hotline that refuses the helper although the person asked for it |

**Why:** relatives, friends and neighbours already help older people with online banking, and many
of them know the older person's sign-in details, which opens the door to privacy loss and financial
abuse (Latulipe, Dsouza and Cumbers, University of Manitoba, CHI 2022; replicated in the United
Kingdom by Barber et al., CHI 2025). Older people also say that helpers tend to do the task for
them instead of showing them (Vaportzis et al. 2017): "Prepare" keeps the decision with the
person. Research: `../ui-ux/references/own-pace.md`.

## Accessibility

- Announce success and undo via a live region; the message does **not** take focus.
- The undo message stays while hovered/focused, can be closed, and is keyboard reachable (WCAG 2.2.1).
- After the action: focus a sensible target (neighbouring row, heading), never lost.
- Button names unambiguous without context ("Delete record Weber" in the row menu).

## Responsive

- At 375 px the primary action stays visible; further actions go into the menu.
- Stacked buttons: the safe action is reached first, the dangerous one not under the thumb.

## Checklist per dangerous action

- [ ] Would undo or deactivate suffice instead of a confirmation?
- [ ] Consequence names object, count, names before confirming?
- [ ] The safe option is default and has initial focus?
- [ ] Success with undo **and** next step?
- [ ] Keyboard, announcement, focus afterwards checked?
- [ ] Worst case protected in several layers?
- [ ] Someone helps with the account: own sign-in for the helper, levels "See", "Prepare", "Act for
      me", visible trail, access the person can end at any time (`help.trustedPerson`)?
- [ ] Something locked or restricted: does it cover only the one action, field or permission at
      risk, and does the rest stay usable, with why, until when and a way back (`protect.scoped`)?
- [ ] AI suggestion for a decision that matters: the person's own view first, the difference
      explained, accepting explicit and undoable, the default changeable (`ai.suggestion`)?

Heuristics (`../ui-ux/references/masters.md`): H3 control and freedom, H5 error prevention,
H9 a way out when blocked (`action.blocked`, `protect.scoped`); group 9, people decide (`ai.suggestion`); group 10, at your own pace (`help.trustedPerson`).

Implementation: mapping of the keys in the design-system mapping
(`../ui-ux/references/design-system-mapping.md`).