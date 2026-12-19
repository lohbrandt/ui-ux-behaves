# ACT rules

Machine-testable parts of UI/UX Behaves, written in the W3C
[ACT Rules Format 1.1](https://www.w3.org/TR/act-rules-format-1.1/) (W3C Recommendation since
February 2026) with the front matter and section layout of the
[ACT Rules Community Group](https://act-rules.github.io/). Each rule has an implementation as an
axe-core check in [`tools/axe/`](../tools/axe/), and its test cases are run against that check.

A behave key is broader than any one rule: the rule tests what a machine can see in the page,
and the "What this rule does not test" list in each rule names what still needs a person.

| Rule | Behave key | Requirement | axe-core rule | Test cases |
|---|---|---|---|---|
| [`uxb-touch-target`](uxb-touch-target.md) | `touch.target` | WCAG 2.5.5 (AAA), 44 × 44 CSS px | `uxb-touch-target` | 3 passed, 3 failed, 3 inapplicable |
| [`uxb-control-visible-text`](uxb-control-visible-text.md) | `control.visible` | suite default, no WCAG criterion | `uxb-control-visible-text` | 4 passed, 4 failed, 2 inapplicable |
| [`uxb-control-shown-at-rest`](uxb-control-shown-at-rest.md) | `control.visible` | suite default, no WCAG criterion | `uxb-control-shown-at-rest` | 2 passed, 2 failed, 3 inapplicable |

The WCAG minimum of 24 × 24 CSS px (2.5.8, AA) is not repeated here: axe-core checks it with its
own rule `target-size`.

## Measure

```sh
cd tools/axe && npm install
node run.js                    # every test case of every rule; exit 1 on any disagreement
node run.js --json result.json # the same, with the per-case outcome as JSON
node run.js --file page.html   # check a page; --url https://… for a live page
```

The test-case run is the consistency measure from the ACT format: an implementation is
*consistent* with a rule when it gives the expected outcome (passed, failed, inapplicable) on
every test case. On 2026-12-19, axe-core 4.14.1 in Chromium: 26 of 26 cases agree, all three
rules consistent.

## Writing a new rule

1. Pick a behave key whose rule names something a machine can measure in the DOM or CSS
   (a size, a visible word, a computed style). Leave judgement ("Is the word clear?") to people.
2. Copy a rule file, keep the `uxb-` prefix for its id and the file name, and map it to the WCAG
   success criterion it tests (`wcag21:` or `wcag22:` keys) or to the behave key
   (`ui-ux-behaves:<key>`, `forConformance: false`) where no criterion asks for it.
3. Write at least one passed, one failed and one inapplicable example as `#### Passed Example 1`
   etc. with an `html` code block; `run.js` reads exactly that layout.
4. Add the check and rule to `tools/axe/uxb-axe-rules.js` with the same id and the tag
   `ui-ux-behaves`, then run `node run.js` until every case agrees.
