---
name: ui-ux-form
description: Forms and input fields. Use when a form, input mask, field or toggle is created or reviewed, when validation, required fields, error messages, warnings, unsaved changes, autosave or submitting are involved, or when a comment, reply or chat field sits next to a video, audio or other media that plays; for date fields also ui-ux-date.
---

# Forms

Principle: **validate late, report close, never lose input.** Errors sit at the field, not in a
toast; every error says how to get it right.

## Field behaves

| Key | Rule | Trap |
|---|---|---|
| `field.focus` | Focus clearly visible | Focus ring removed by styling |
| `field.validating` | "Checking …" only for server checks (duplicate, reference number) | Check on every keystroke |
| `field.valid` | Success only for hard fields (password, IBAN checksum) | Green tick on every field |
| `field.invalid` | Message at the field: problem + solution ("A German IBAN has 22 characters") | "Invalid input" |
| `field.warning` | Non-fatal: allow, warn ("Date falls on a weekend") | Warning blocks saving |
| `field.optional` | Required is the norm; optional is marked "(optional)" | Asterisk without explanation |
| `field.readonly` / `field.disabled` | Always say why (permission, status) | Silent grey |
| `field.override` | Check can be overridden for address/phone; never for IBAN or reference numbers | User cannot proceed |
| `field.repeatedError` | From the 2nd identical error, more help (example, short steps, help link to the exact section); from the 3rd, a way to ask a person | Same text over and over |

**Timing:** validate on leaving the field (`on-blur`) and on submit. While typing only to remove an
error already shown. Parse tolerantly: spaces, groups, upper/lower case.

## Form behaves

| Key | Rule |
|---|---|
| `form.errorSummary` | On submit with errors: summary at the top with links to the fields, focus on the summary or the first field; never the only indication |
| `form.submitting` | Submit button shows progress, double click has no effect |
| `form.submitSuccess` | Specific, with next step (`ui-ux-active`) |
| `form.submitFailed` | Input stays, reason in user language, "Try again" |
| `form.dirty` / `form.dirtyGuard` | Unsaved changes visible; ask on leaving ("Discard changes" / "Keep editing") |
| `form.autosave` | Where interruptions are frequent (data entry on the phone): draft saved automatically, state visible ("Saved 10:42") |

**Default: the submit button stays enabled.** A disabled button does not explain what is missing,
cannot be focused by keyboard users and is often missed by screen readers. Pressing it shows the
field errors and the summary instead (`form.errorSummary`). Exceptions where disabling is fine:

- While sending (`form.submitting`), to prevent a double submit; the button shows progress.
- A short form (one to three fields, all visible) where the missing input is obvious and a hint next
  to the button says what is needed, for example a search with one field.
- A block that the user cannot resolve in the form (no right, a closed period): then a visible hint
  with the reason and a way out (`action.blocked`).

Whatever the case, the reason is visible on screen, not only in a tooltip.

**Toggles** take effect immediately, without a save button. The label says what happens and where
("Show in lists"), not only the object. If the toggle acts outside the page, the help text below
names the place, ideally with a link. No toggle for something that only applies after submitting;
use a checkbox or a choice instead (mapping, feedback: `ui-ux/references/masters.md`).

Concurrent editing: conflict protection instead of silent overwriting (`status.conflict`).

## Writing next to media

| Key | Rule | Trap |
|---|---|---|
| `media.pauseOnInput` | **Pause while writing is the default; the person decides.** As soon as a text field on the same screen gets focus (comment, reply, chat, caption, search), every video, audio, animation with sound, story and carousel that plays by itself pauses at its position. It stays paused until the person presses play; sending or leaving the field does not restart it. Nothing advances to the next item while the field has focus. The play control shows the paused state; the draft is kept. A switch "Keep playing while I write" (off by default) lets the person turn this off; it is not a ban | Video keeps running behind the comment field by default; the next clip or story starts while typing; no way to keep watching for those who want to; the switch hidden deep in the settings or reset on every visit |

**Why:** writing needs the whole attention. Picture and sound that keep running pull it away,
create time pressure ("say it before the moment is gone") and push people to type faster than they
think. On the go, eyes and mind are already split between the screen and the street; media that
keeps playing takes the rest. Pausing returns control to the person (H3) and matches WCAG 2.2.2
Pause, Stop, Hide and 1.4.2 Audio Control. The rule forbids nothing: whoever wants to keep watching
switches it on, and the app respects that choice.

**The switch "Keep playing while I write":** off by default. Reachable in one step from the field
(for example a small control in the comment sheet) and in the personal settings, both the same
setting. Remembered per person on the server, so it holds after reloading and on another device;
switching it off again works in the same places. When it is on, media plays and advances as it
would without the field.

**Exceptions to the default:**
- Writing *about* a moment is the task (timestamp comments, transcription, captioning, notes on a
  recording): the media still pauses on focus by default and the comment takes the paused
  position as its timestamp. Play/pause and "back 5 s" work by keyboard from inside the field.
- Live content that cannot be paused (a live stream, a call): it keeps running, but its sound is
  lowered while the field has focus, and nothing new starts on its own. Where the stream is
  buffered, pausing (time shift) is offered.

**Acceptance criteria** (adapt to the screen):

1. Given a video plays with sound, when the comment field gets focus, then the video pauses within
   a moment at its current position and the play control shows "Play".
2. Given the person sends the comment or leaves the field, the video stays paused until the person
   presses play; the position is unchanged.
3. While the field has focus, no next clip, story or carousel slide starts by itself.
4. With the keyboard alone and with a screen reader, focus stays in the field when the media pauses;
   no announcement interrupts the typing; the play control's accessible name says "Play".
5. Given the person switched on "Keep playing while I write" at the field or in the settings, the
   media keeps playing while they write, also after reloading and on another device; the switch is
   off for everyone who never touched it and can be switched off again in the same places.
6. On a phone, the same holds when the on-screen keyboard opens.

## Accessibility

- Every field has a visible label (a placeholder is not a label); help and error connected via
  `aria-describedby`, invalid via `aria-invalid`.
- The error summary is announced; links jump into the field.
- `autocomplete` and a matching input mode (email, number, phone).
- Order of fields = reading order = tab order.

## Responsive

- Form in a narrow column (about half width) at 1280 px; at 375 px single column, full width.
- Buttons not covered by the on-screen keyboard; error summary stays reachable at the top.

## Common mistakes

- Validating while typing; errors as toast or tooltip.
- Form cleared after a server error.
- Disabled submit button without a reason.
- Required-field errors on first opening.
- A toggle whose effect cannot be seen and whose label does not say where it happens.
- A video, sound or story that keeps playing or advances by default while the person writes a comment.
- No way to keep watching for those who want to (a ban instead of a default).

## Checklist

- [ ] Validation on-blur + on-submit, message at the field with a solution?
- [ ] Error summary with links and focus?
- [ ] Server error: input kept, "Try again"?
- [ ] Leave guard for unsaved changes?
- [ ] Labels, `autocomplete`, announcements checked; single column at 375 px?
- [ ] Media pauses by default when a text field gets focus, plays again only when the person starts it, and "Keep playing while I write" can be switched on (`media.pauseOnInput`)?

Heuristics (`../ui-ux/references/masters.md`): H2 the users' words (toggle label names the effect), H3 user control (media pauses while writing), H5 error prevention, H6 recognition,
H9 recover from errors, H10 help after repeated errors (`field.repeatedError`).

Implementation: mapping of the keys in the design-system mapping (`ui-ux/references/design-system-mapping.md`).
