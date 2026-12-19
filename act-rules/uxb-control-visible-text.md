---
id: uxb-control-visible-text
name: Button, link, menu entry and tab show a word
rules_format: 1.1
rule_type: atomic
description: |
  This rule checks that every button, link, menu entry and tab shows a visible word or number,
  not only an icon or a symbol.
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

- the element is a `button`, an `a` element with an `href` attribute, a `summary`, an `input`
  element whose `type` is `button`, `submit`, `reset` or `image`, or an element with the
  `role` attribute `button`, `link`, `menuitem` or `tab`; and
- the element is not hidden for everyone (`display: none`, `visibility: hidden`).

## Expectation

Each target element has a **visible word**: its [visible text content][], the visible value of an
`input` button, or the visible text of a `label` or of an element referenced by
`aria-labelledby`, contains two letters in a row or a digit.

Characters that express [non-text content][] do not count as a word: symbols such as "×", "☰",
"⋮", "‹", "+", emoji, a single letter used as a symbol ("X" for close), and icon-font ligatures
such as "delete" drawn as an icon. Text that is hidden visually but kept for screen readers
(a "visually hidden" class) is not visible and does not count either.

## Background

The rule is the measurable part of the behave key [`control.visible`][control.visible]: icons
carry a text label by default, and the menu button carries the word "Menu". In Leung, McGrenere
and Graf (2011), adults of 65 and over understood 38 % of phone icons without a label and 71 %
with one. A label for screen readers (`aria-label`) is required by WCAG 4.1.2 but does not help a
person who sees the icon and does not know what it means; this rule asks for the word on screen.

The rule is a safe default, not a ban. Each person can switch to "Icons only" in the personal
settings; the page is tested with the default setting. This rule maps to no WCAG success
criterion and is not needed for WCAG conformance. It is close to the W3C pattern "Clearly
identify controls and their use" in [Making Content Usable for People with Cognitive and Learning
Disabilities][coga].

What this rule does not test, and needs a person or another rule:

- whether the word says what the control does ("Click here" passes);
- whether links look like links and buttons like buttons;
- whether "Back" and the way to the start page are visible in the same place on every screen.

### Assumptions

- The page is tested with the person's default settings ("Icons only" off).
- A digit counts as a word so that page numbers ("1", "2", "3") and counters pass.
- A logo that links to the start page without a visible word fails this rule; add "Start page"
  next to it, or a visible "Home" link elsewhere and review the result.

### Accessibility Support

- Icon-font ligatures are detected with axe-core's `ignoreIconLigature` heuristic, which compares
  rendered glyph widths and may miss some icon fonts.

### Bibliography

- Leung, R., McGrenere, J., Graf, P. (2011). [Age-related differences in the initial usability of
  mobile device icons](https://doi.org/10.1080/01449290903171308). Behaviour & Information
  Technology 30(5), 629–642.
- [W3C, Making Content Usable for People with Cognitive and Learning Disabilities][coga]
- [`skills/ui-ux/references/own-pace.md`](../skills/ui-ux/references/own-pace.md)

## Test Cases

### Passed

#### Passed Example 1

A button with an icon and a visible word.

```html
<button><svg width="16" height="16" aria-hidden="true"><rect width="16" height="16" /></svg> Delete</button>
```

#### Passed Example 2

A menu button that carries the word "Menu" next to the hamburger symbol.

```html
<button aria-expanded="false">☰ Menu</button>
```

#### Passed Example 3

A submit button whose visible text comes from its `value`.

```html
<form><input type="submit" value="Send" /></form>
```

#### Passed Example 4

A page number in a pagination link.

```html
<nav aria-label="Pages"><a href="?page=2">2</a></nav>
```

### Failed

#### Failed Example 1

An icon button whose name exists only for screen readers (`aria-label`).

```html
<button aria-label="Delete"><svg width="16" height="16" aria-hidden="true"><rect width="16" height="16" /></svg></button>
```

#### Failed Example 2

A hamburger menu button that shows only the symbol; the word "Menu" is visually hidden.

```html
<style>
	.sr-only {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip: rect(0 0 0 0);
		white-space: nowrap;
	}
</style>
<button aria-expanded="false">☰<span class="sr-only">Menu</span></button>
```

#### Failed Example 3

A close button that shows only "×".

```html
<div role="dialog" aria-label="Notice"><button>×</button></div>
```

#### Failed Example 4

A link that consists only of an image (a logo).

```html
<a href="/"><img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="Start page" width="40" height="40" /></a>
```

### Inapplicable

#### Inapplicable Example 1

A text field, which is not a button, link, menu entry or tab.

```html
<label>Name <input type="text" /></label>
```

#### Inapplicable Example 2

An icon button that is hidden for everyone.

```html
<button aria-label="Delete" style="display: none">🗑</button>
```

[visible text content]: https://act-rules.github.io/glossary/#visible-text-content
[non-text content]: https://www.w3.org/TR/WCAG22/#dfn-non-text-content
[coga]: https://www.w3.org/TR/coga-usable/
[control.visible]: ../skills/ui-ux/SKILL.md
