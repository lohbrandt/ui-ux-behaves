---
id: uxb-touch-target
name: Target that can be tapped or clicked is at least 44 by 44 CSS pixels
rules_format: 1.1
rule_type: atomic
description: |
  This rule checks that every element a person can tap or click, outside running text, offers a
  target of at least 44 by 44 CSS pixels.
accessibility_requirements:
  wcag21:2.5.5: # Target Size (Enhanced) (AAA)
    forConformance: true
    failed: not satisfied
    passed: further testing needed
    inapplicable: further testing needed
  ui-ux-behaves:touch.target: # Large enough to hit, far enough from harm
    forConformance: false
    failed: not satisfied
    passed: further testing needed
    inapplicable: further testing needed
input_aspects:
  - Accessibility Tree
  - DOM Tree
  - CSS Styling
acknowledgments:
  authors:
    - UI/UX Behaves
---

## Applicability

This rule applies to any HTML element for which all the following is true:

- the element has a [semantic role][] that is a [widget role][]; and
- the element is [focusable][]; and
- the element is not part of a block of running text (a link inside a sentence); and
- the element is not an `area` element and not in the SVG namespace; and
- the element is not hidden for everyone (`display: none`, `visibility: hidden`).

## Expectation

Each target element has a **hit area** whose width and height are both at least 44 CSS pixels.
The hit area is the element's border box; for a checkbox or radio button it is the largest of
the element's border box and the border boxes of its `label` elements, because clicking the
label operates the control.

## Background

The rule is the measurable part of the behave key [`touch.target`][touch.target]: everything that
can be tapped or clicked is at least 44 × 44 CSS px, never below 24 × 24. The lower bound of
24 × 24 is [WCAG 2.5.8 Target Size (Minimum)][sc258] and is already checked by the axe-core rule
`target-size` (WCAG 2.2 AA). This rule tests the suite's default, which equals
[WCAG 2.5.5 Target Size (Enhanced)][sc255] (AAA). Leitão and Silva (2012) found that people of 65
to 95 hit best with targets of 14 to 17.5 mm; 44 CSS px is about 7 to 9 mm on a phone, so it is
the floor, not the goal. Where a person has switched on "Larger controls", raise the threshold
with the check option `minSize`.

What this rule does not test, and needs a person or another rule:

- the main action of a screen being at least 48 px high and full width on a phone;
- the distance of 16 px between an action that deletes, sends or pays and an everyday action;
- nothing new appearing under the finger where a button just was;
- one tap or click being enough (no double tap, long press or drag).

### Assumptions

- The page is tested at the default zoom with a viewport of 1280 × 800 CSS px, and in the state
  a person sees first, with the default settings ("Larger controls" off).
- The rule assumes that no larger target on the same page offers the same function and that the
  size is not essential. These WCAG 2.5.5 exceptions ("Equivalent", "Essential") are not
  detected; where one applies, a failed target can still satisfy 2.5.5.
- Padding counts, `margin` does not: a hit area larger than the visible element (transparent
  padding, a pseudo-element with a larger box) counts only where it is part of the border box.
  Hit areas widened with a positioned `::before` or `::after` are not measured and may cause a
  false `failed`.

### Accessibility Support

- Browsers that do not expose the `label` of a checkbox or radio button as clickable would make
  the label part of the hit area meaningless; all current browsers do.

### Bibliography

- [WCAG 2.2, 2.5.5 Target Size (Enhanced)][sc255]
- [WCAG 2.2, 2.5.8 Target Size (Minimum)][sc258]
- Leitão, R., Silva, P. A. (2012). [Target and spacing sizes for smartphone user interfaces for
  older adults](https://mural.maynoothuniversity.ie/6045/1/PS-Target-Spacing.pdf). PLoP '12.
- [`skills/ui-ux/references/own-pace.md`](../skills/ui-ux/references/own-pace.md)

## Test Cases

### Passed

#### Passed Example 1

A button of 48 × 48 CSS px.

```html
<button style="width: 48px; height: 48px">Save</button>
```

#### Passed Example 2

An icon of 16 px inside a button whose padding makes the hit area 44 × 44 CSS px.

```html
<button style="padding: 14px; border: 0; line-height: 0" aria-label="Delete">
	<svg width="16" height="16" aria-hidden="true"><rect width="16" height="16" /></svg>
</button>
```

#### Passed Example 3

A checkbox of 13 px whose wrapping `label` is 44 px high and wider than 44 px.

```html
<label style="display: inline-flex; align-items: center; min-height: 44px; padding: 0 8px">
	<input type="checkbox" /> Remember me
</label>
```

### Failed

#### Failed Example 1

An icon button of 16 × 16 CSS px.

```html
<button style="width: 16px; height: 16px; padding: 0; border: 0" aria-label="Close">×</button>
```

#### Failed Example 2

A button that is wide enough but only 32 px high.

```html
<button style="width: 120px; height: 32px">Edit</button>
```

#### Failed Example 3

A link on its own (not in a sentence) whose box is only about 20 px high.

```html
<p><a href="/help" style="font-size: 16px; line-height: 20px">Help</a></p>
<p><a href="/privacy" style="font-size: 16px; line-height: 20px">Privacy</a></p>
```

### Inapplicable

#### Inapplicable Example 1

A link inside a sentence of running text.

```html
<p>
	Read the <a href="/terms">terms of use</a> before you sign the contract with the association,
	and ask us if anything in them is unclear to you.
</p>
```

#### Inapplicable Example 2

A button that is hidden for everyone.

```html
<button style="display: none; width: 16px; height: 16px">Close</button>
```

#### Inapplicable Example 3

A heading, which is not a widget.

```html
<h1 style="font-size: 12px">Your appointments</h1>
```

[semantic role]: https://act-rules.github.io/glossary/#semantic-role
[widget role]: https://www.w3.org/TR/wai-aria-1.2/#widget_roles
[focusable]: https://act-rules.github.io/glossary/#focusable
[sc255]: https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced
[sc258]: https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum
[touch.target]: ../skills/ui-ux/SKILL.md
