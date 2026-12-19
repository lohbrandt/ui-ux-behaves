# UI/UX Behaves for axe-core

[`uxb-axe-rules.js`](uxb-axe-rules.js) adds the rules in [`act-rules/`](../../act-rules/) to
[axe-core](https://github.com/dequelabs/axe-core) (4.14 or later). Load it after axe-core; it
calls `axe.configure` itself. All rules carry the tag `ui-ux-behaves`.

```js
// Playwright, in any test of your own product
await page.addScriptTag({ path: require.resolve('axe-core') });
await page.addScriptTag({ path: 'path/to/uxb-axe-rules.js' });
const result = await page.evaluate(() =>
  axe.run(document, { runOnly: { type: 'tag', values: ['ui-ux-behaves'] } })
);
expect(result.violations).toEqual([]);
```

Run it together with the axe-core defaults (WCAG A and AA) by leaving `runOnly` out; the
`ui-ux-behaves` rules then run along with the built-in ones.

The thresholds are options. Where a person has switched on "Larger controls", test with a larger
target:

```js
axe.configure({ checks: [{ id: 'uxb-target-size-44', options: { minSize: 56 } }] });
```

In Node, `require('./uxb-axe-rules.js')` returns the same configuration object without
configuring anything.

[`run.js`](run.js) runs the test cases of the ACT rules against these checks
(`node run.js`), or checks one page (`node run.js --file demo.html`, `--url …`).
[`demo.html`](demo.html) is a small page with the typical traps: three icon buttons of 20 px,
one of them shown only on hover, and a hamburger menu without a visible word.
