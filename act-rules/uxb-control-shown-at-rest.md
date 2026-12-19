---
id: uxb-control-shown-at-rest
name: Control that can be reached is visible without hovering
rules_format: 1.1
rule_type: atomic
description: |
  This rule checks that every control a person can reach is visible on screen in its resting
  state, not only while the pointer hovers over it or the row around it.
accessibility_requirements:
  ui-ux-behaves:control.visible: # Every action has a visible control with a word on it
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
- the element is not part of a block of running text; and
- the element is not an `a` element whose `href` points to the same page (a skip link); and
- the element is not hidden for everyone (`display: none`, `visibility: hidden`).

## Expectation

Each target element is visible on screen while no pointer hovers over the page and nothing has
focus: neither the element nor any of its ancestors has a computed `opacity` of 0, and the element
is not clipped to nothing, moved off screen or reduced to zero size.

## Background

The rule is the measurable part of the behave key [`control.visible`][control.visible]: actions
that appear only on hover are the typical trap. A person on a touch screen cannot hover, and a
person who reads carefully does not move the pointer across every row to discover actions. Such
controls are reachable by keyboard and screen reader, which is why the WCAG rules do not catch
them, but a sighted person does not know they exist.

The test runs in the resting state: the page is loaded and nothing is pointed at. A row action
made transparent with `opacity: 0` and shown with `:hover` fails; the same action shown at rest
passes.

What this rule does not test, and needs a person or another rule:

- controls inserted into the page only on hover (`display: none` until `:hover`); they are hidden
  for everyone at rest and therefore not applicable;
- actions that exist only as a gesture (swipe, long press, drag) or keyboard shortcut without any
  control;
- whether a collapsed navigation carries the word "Menu" (see `uxb-control-visible-text`).

### Assumptions

- Skip links that appear on keyboard focus are a WCAG technique ([G1][g1]) and are excluded.
- Content scrolled out of the viewport is still "visible on screen" in the sense of axe-core;
  the rule tests hiding, not scrolling.

### Accessibility Support

There are no accessibility support issues known.

### Bibliography

- [W3C, Making Content Usable for People with Cognitive and Learning Disabilities][coga], pattern
  "Clearly identify controls and their use"
- [`skills/ui-ux/references/own-pace.md`](../skills/ui-ux/references/own-pace.md)

## Test Cases

### Passed

#### Passed Example 1

A row action that is always shown.

```html
<table>
	<tr>
		<td>Invoice 2026-114</td>
		<td><button>Delete</button></td>
	</tr>
</table>
```

#### Passed Example 2

A menu button whose menu entries are not part of the page until it opens.

```html
<button aria-expanded="false">Menu</button>
<ul hidden>
	<li><a href="/settings">Settings</a></li>
</ul>
```

### Failed

#### Failed Example 1

A row action that is transparent until the pointer hovers over the row.

```html
<style>
	tr .row-action {
		opacity: 0;
	}
	tr:hover .row-action {
		opacity: 1;
	}
</style>
<table>
	<tr>
		<td>Invoice 2026-114</td>
		<td><button class="row-action">Delete</button></td>
	</tr>
</table>
```

#### Failed Example 2

A toolbar whose buttons are transparent until the pointer hovers over the card.

```html
<style>
	.card .toolbar {
		opacity: 0;
	}
	.card:hover .toolbar {
		opacity: 1;
	}
</style>
<div class="card">
	<p>Photo from the summer party</p>
	<div class="toolbar"><button>Share</button> <button>Download</button></div>
</div>
```

### Inapplicable

#### Inapplicable Example 1

A skip link that appears only on keyboard focus.

```html
<style>
	.skip {
		position: absolute;
		left: -9999px;
	}
	.skip:focus {
		left: 0;
	}
</style>
<a class="skip" href="#main">Skip to content</a>
<main id="main"><h1>Appointments</h1></main>
```

#### Inapplicable Example 2

A button that is hidden for everyone.

```html
<button style="visibility: hidden">Delete</button>
```

#### Inapplicable Example 3

A paragraph, which is not a control.

```html
<p style="opacity: 0">Saved.</p>
```

[semantic role]: https://act-rules.github.io/glossary/#semantic-role
[widget role]: https://www.w3.org/TR/wai-aria-1.2/#widget_roles
[focusable]: https://act-rules.github.io/glossary/#focusable
[g1]: https://www.w3.org/WAI/WCAG22/Techniques/general/G1
[coga]: https://www.w3.org/TR/coga-usable/
[control.visible]: ../skills/ui-ux/SKILL.md
