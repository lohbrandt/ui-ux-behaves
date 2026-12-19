/*
 * UI/UX Behaves rules as axe-core checks.
 *
 * Load this file after axe-core (4.14 or later) in the page under test. It adds three rules,
 * each the implementation of one ACT rule in `act-rules/`:
 *
 *   uxb-touch-target            → act-rules/uxb-touch-target.md            (touch.target)
 *   uxb-control-visible-text    → act-rules/uxb-control-visible-text.md    (control.visible)
 *   uxb-control-shown-at-rest   → act-rules/uxb-control-shown-at-rest.md   (control.visible)
 *
 * Every rule carries the tag `ui-ux-behaves`, so one run covers them all:
 *
 *   axe.run(document, { runOnly: { type: 'tag', values: ['ui-ux-behaves'] } })
 *
 * The thresholds are options and can be changed per project, for example on a product where
 * the person has switched on "Larger controls":
 *
 *   axe.configure({ checks: [{ id: 'uxb-target-size-44', options: { minSize: 56 } }] })
 *
 * In Node the same configuration is exported as `module.exports`, without configuring anything.
 */
(function (root) {
  'use strict';

  var HELP_BASE = 'https://github.com/lohbrandt/ui-ux-behaves/blob/main/act-rules/';

  // Bounding box of what a person can actually hit: the element itself, or for a checkbox or
  // radio button the largest of the element and its visible <label>s (clicking the label
  // toggles the control, so the label is part of the target).
  function hitBox(node) {
    var box = node.getBoundingClientRect();
    var best = { width: box.width, height: box.height };
    if (node.labels && /^(checkbox|radio)$/i.test(node.type || '')) {
      for (var i = 0; i < node.labels.length; i++) {
        var l = node.labels[i].getBoundingClientRect();
        if (l.width * l.height > best.width * best.height) {
          best = { width: l.width, height: l.height };
        }
      }
    }
    return best;
  }

  // A word or a number: two letters in a row, or one digit. Characters that express non-text
  // content ("×", "☰", "⋮", "‹", emoji, a lone "X") are not a word.
  function hasWord(text) {
    return /\p{L}{2,}|\p{N}/u.test(text || '');
  }

  function visibleText(node, virtualNode) {
    var tag = node.nodeName.toLowerCase();
    var type = (node.getAttribute('type') || '').toLowerCase();
    if (tag === 'input') {
      if (type === 'image') return '';
      if (/^(button|submit|reset)$/.test(type)) {
        // Browsers show "Submit" / "Reset" when no value is given.
        return node.hasAttribute('value') ? node.value : type === 'button' ? '' : type;
      }
    }
    var own = axe.commons.text.visibleVirtual(virtualNode, false, false, {
      ignoreIconLigature: true
    });
    if (hasWord(own)) return own;
    // A visible <label for> or a visible element referenced by aria-labelledby also counts.
    var parts = [];
    if (node.labels) {
      for (var i = 0; i < node.labels.length; i++) parts.push(node.labels[i]);
    }
    var ids = (node.getAttribute('aria-labelledby') || '').split(/\s+/);
    for (var j = 0; j < ids.length; j++) {
      var ref = ids[j] && node.ownerDocument.getElementById(ids[j]);
      if (ref) parts.push(ref);
    }
    for (var k = 0; k < parts.length; k++) {
      var vRef = axe.utils.getNodeFromTree(parts[k]);
      if (vRef && axe.commons.dom.isVisibleOnScreen(vRef)) {
        var t = axe.commons.text.visibleVirtual(vRef);
        if (hasWord(t)) return t;
      }
    }
    return own;
  }

  var config = {
    checks: [
      {
        id: 'uxb-target-size-44',
        options: { minSize: 44 },
        evaluate: function (node, options) {
          var min = (options && options.minSize) || 44;
          var box = hitBox(node);
          var w = Math.round(box.width * 10) / 10;
          var h = Math.round(box.height * 10) / 10;
          this.data({ width: w, height: h, minSize: min });
          // Sub-pixel rounding (43.99) must not fail a 44 px target.
          return box.width + 0.05 >= min && box.height + 0.05 >= min;
        },
        metadata: {
          impact: 'serious',
          messages: {
            pass: 'Target is ${data.width} × ${data.height} CSS px, at least ${data.minSize} × ${data.minSize}',
            fail: 'Target is only ${data.width} × ${data.height} CSS px; make it (or its padded hit area) at least ${data.minSize} × ${data.minSize}'
          }
        }
      },
      {
        id: 'uxb-has-visible-word',
        evaluate: function (node, options, virtualNode) {
          var text = visibleText(node, virtualNode);
          this.data({ text: (text || '').trim() });
          return hasWord(text);
        },
        metadata: {
          impact: 'moderate',
          messages: {
            pass: 'Control shows the word "${data.text}"',
            fail: 'Control shows no word ("${data.text}"); put a visible text label next to the icon'
          }
        }
      },
      {
        id: 'uxb-not-transparent',
        evaluate: function (node) {
          var el = node;
          while (el && el.nodeType === 1) {
            var style = window.getComputedStyle(el);
            if (parseFloat(style.opacity) === 0) {
              this.data({ cause: 'opacity: 0' + (el === node ? '' : ' on an ancestor') });
              return false;
            }
            el = el.parentElement || (el.getRootNode && el.getRootNode().host) || null;
          }
          var vNode = axe.utils.getNodeFromTree(node);
          if (!axe.commons.dom.isVisibleOnScreen(vNode)) {
            this.data({ cause: 'not visible on screen (clipped, off screen or zero size)' });
            return false;
          }
          return true;
        },
        metadata: {
          impact: 'serious',
          messages: {
            pass: 'Control is visible without pointing at it',
            fail: 'Control can be reached but is not visible at rest (${data.cause}); it probably appears only on hover or focus'
          }
        }
      }
    ],
    rules: [
      {
        id: 'uxb-touch-target',
        impact: 'serious',
        selector: '*',
        matches: 'widget-not-inline-matches',
        tags: ['ui-ux-behaves', 'uxb.touch.target', 'wcag2aaa', 'wcag255'],
        metadata: {
          description: 'Ensure every target that can be tapped or clicked is at least 44 × 44 CSS px',
          help: 'Targets must be large enough to hit with an unsteady finger (touch.target)',
          helpUrl: HELP_BASE + 'uxb-touch-target.md'
        },
        all: [],
        any: ['uxb-target-size-44'],
        none: []
      },
      {
        id: 'uxb-control-visible-text',
        impact: 'moderate',
        selector:
          'button, [role="button"], a[href], [role="link"], [role="menuitem"], [role="tab"], ' +
          'summary, input[type="button"], input[type="submit"], input[type="reset"], input[type="image"]',
        tags: ['ui-ux-behaves', 'uxb.control.visible', 'best-practice'],
        metadata: {
          description: 'Ensure every button, link, menu entry and tab shows a word, not only an icon',
          help: 'Controls must carry a visible word by default (control.visible)',
          helpUrl: HELP_BASE + 'uxb-control-visible-text.md'
        },
        all: [],
        any: ['uxb-has-visible-word'],
        none: []
      },
      {
        id: 'uxb-control-shown-at-rest',
        impact: 'serious',
        // In-page links (skip links) may appear on keyboard focus only; see the ACT rule.
        selector: '*:not(a[href^="#"])',
        matches: 'widget-not-inline-matches',
        excludeHidden: true,
        tags: ['ui-ux-behaves', 'uxb.control.visible', 'best-practice'],
        metadata: {
          description: 'Ensure controls that can be reached are visible without hovering or focusing first',
          help: 'Controls must not appear only on hover (control.visible)',
          helpUrl: HELP_BASE + 'uxb-control-shown-at-rest.md'
        },
        all: ['uxb-not-transparent'],
        any: [],
        none: []
      }
    ]
  };

  if (typeof module === 'object' && module.exports) {
    module.exports = config;
  } else if (root && root.axe) {
    root.axe.configure(config);
  }
})(typeof window !== 'undefined' ? window : this);
