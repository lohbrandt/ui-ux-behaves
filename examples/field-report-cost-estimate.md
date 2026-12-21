# Field report: a cost estimate for patients (anonymised)

A real prototype, checked with the suite in December 2026. It explains a treatment cost plan to
patients on their phone: what the plan says, what they will probably pay themselves depending on
how they are insured, and what to do before they sign. No names, no patient data; the figures in
the walkthroughs are test values.

Each round used the procedures `walkthrough`, `copy-check` and `review`, plus the product's own
automated tests (logic tests and browser tests with axe-core, no serious violations). All findings
below were fixed unless marked open. A test with three to five real patients, one per kind of
insurance, is still to come; the report says so itself.

## Round 1: understand the plan, note a question (suite 1.6.0)

Walkthrough, newcomer on a phone:

| Step | Result | Finding → fix |
|---|---|---|
| Find what I pay myself | missed: it was at the very bottom | Summary "What you will probably pay yourself" at the top |
| Note a question about one item | the right action was missing | "Note a question" inside every expanded item |
| Feedback after noting | ok: message plus "Noted ✓" on the item, which now stays | – |

Review:

| Severity | Principle | Finding | Fix |
|---|---|---|---|
| high | keyboard focus | switching tabs with the arrow keys lost the focus | fixed |
| medium | `status.success` | a success message lay on top of "Send" | messages moved to the top |
| low | H9 errors with a way out | an unreadable photo was dropped silently | message with a next step |
| low | no stuttering (copy-check) | the word "question" six times in one list | reworded |
| low, open | H3 control | the chat history cannot be cleared | later |

## Round 2: who pays what, by kind of insurance (suite 1.6.0)

Walkthrough "What do I pay with a supplementary insurance, and what must I do first?":

| Step | Result | Finding → fix |
|---|---|---|
| Start entering my own details | missed: example buttons looked like the own choice, "Enter my own details" was a small link | "Enter my own details" as the main button, examples below and clearly marked as demos |
| Find what to do before signing | missed: the to-do list was below the whole table of items | to-do list right under "Who pays what" |

Review, highest finding: an error text that appeared when a field was left pushed "Apply" down, so
the tap went into empty space. Fix: no field check when the focus moves to the form's own buttons;
the form is checked on submit. Also fixed: one term for what patients pay themselves instead of two, and example
buttons that all began with the same word.

## Round 3: the same prototype, checked again with suite 1.13.1

The first two rounds had version 1.6.0 loaded. Checked again with 1.13.1 (review with all ten
groups, including "Seeing and hearing" and "At your own pace"), the newer rules found three things
the old version had missed:

| Severity | Behave key | Finding | Fix |
|---|---|---|---|
| high | `time.ownPace` | messages with "Undo" or "Open list" left after 10 seconds; people who read slowly lost the Undo | they stay until closed or until the person changes the section; bare confirmations still leave after 10 seconds |
| medium | `form.dirty`, `form.autosave` | values typed but not applied were not marked and were lost on reload | text "Not applied yet. Your input is kept as a draft."; the draft survives reloading and switching tabs |
| medium | `touch.target` | chips of 36 px, text links, message buttons, checkbox rows below 44 px | every target at least 44 px, "Apply" 48 px and wide |

Without findings: `control.visible`, `signal.redundant`, `flow.steps`, `ai.suggestion`.

A later round added two optional fields to the insurance form, built along `ui-ux-form`: label
with unit, "(optional)", help with an example, error at the field and linked from the error
summary. It found one more overlap: a long "Example applied" message ran into its own "Undo" and
close buttons.

## What went into the evals

Three cases come from this report, written in other domains so they test the rule, not the
product: `evals/time-undo-message` (a message with Undo must not leave on a timer),
`evals/form-apply-draft` (input that is not applied is marked and kept as a draft) and
`evals/form-blur-shift` (an error text must not move the button under the finger).
