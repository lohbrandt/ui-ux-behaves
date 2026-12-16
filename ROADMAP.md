# Roadmap

How UI/UX Behaves gets better: one measured round at a time. Every number here comes from
`tools/scorecard.py` (definitions and thresholds in [`evals/README.md`](evals/README.md)).

## The cycle

Every version goes through the same five steps. One round at a time, never several in parallel.

1. **Measure.** Full eval run overnight on the maintainer's Mac (positive cases with and without the
   plugin, negative cases without a baseline), then `tools/scorecard.py --gate`.
2. **Analyze and prioritize.** Read the scorecard, pick the few cases or rules that cost the most.
3. **Improve.** One pull request for the round, with the expected effect on named metrics.
4. **Review and merge.** The maintainer reviews and merges.
5. **Re-measure.** Re-run the changed cases (or everything, see below) and compare with the last
   release.

**Ship rule.** A version ships only when the numbers improve:

- every gate that passed before still passes, and every gate the version targets passes;
- no case gets a lift below −20 pp, and no case that had positive lift drops to negative;
- at least one target metric moves the way the round said it would.

Compare like with like: same model, same case set, same runs per case. A model change means a new
baseline before anything else (lift shrinks when the model gets better on its own). With 3 runs per
case one run is 33 pp, so a single-case move of one run is noise, not a result.

## Baseline: 1.9.0 (2026-12-16)

First full run: 51 cases (48 positive, 3 negative) × 3 runs, Claude Code 2.1.348, about 2 h 50 min,
34 USD. Raw result kept outside the repository (`evals/results/` is ignored).

| Metric | 1.9.0 |
|---|---|
| Pass rate with the plugin | 85 % [79, 90] (without: 51 %) |
| Skill lift, suite mean | **+34.0 pp** [+24.7, +44.8], normalized gain 0.70 |
| Skill lift, worst case | **−66.7 pp** (`captions`): gate fails |
| Negative-lift cases | 5: `captions`, `action-deactivate`, `action-confirm-typed`, `status-save`, `dialog-form` |
| Zero-lift cases | 20: 17 at the ceiling (100 % with and without), 3 stuck below it (`view-zoom` 0 % / 0 %, `action-permissions` and `page-states` 67 % / 67 %) |
| Positive cases with every run passing | 32 of 48 (harness count incl. negatives: 35 of 51) |
| Trigger recall | 100 % (144 of 144 runs) |
| False trigger rate | 0 % on 9 runs (3 negatives); interval up to 30 %, too few runs to count |
| Behave-key, sub-skill, context coverage | 100 %, 100 %, 100 % |
| Edge-case share | 40 % |
| Grader agreement (κ), judge sensitivity | not measured |
| Extra cost per lift point | 0.001 USD |

The harness summary reads 86 % and +33 pp because it averages over all 51 cases, negatives
included; this roadmap uses the scorecard figures over the 48 positive cases.

## Targets per version

Gates in **bold**. "=" means hold the value.

| Metric | 1.9.0 (measured) | 1.10.1 | 1.11 | 2.0 |
|---|---|---|---|---|
| Pass rate with the plugin | 85 % | ≥ 88 % | ≥ 90 % | ≥ 90 % |
| **Skill lift, suite mean** | +34 pp | ≥ +34 pp | ≥ +38 pp | ≥ +38 pp |
| **Skill lift, worst case** | −66.7 pp | **≥ −20 pp** | ≥ 0 pp | ≥ 0 pp |
| Negative-lift cases | 5 | ≤ 1 | 0 | 0 |
| Stuck cases (lift 0, pass < 100 %) | 3 | ≤ 1 | 0 | 0 |
| **Trigger recall** | 100 % | ≥ 95 % | ≥ 95 % | ≥ 95 % |
| **False trigger rate** | 0 % (9 runs) | ≤ 5 % on all 12 negatives | ≤ 5 % at 5 runs | ≤ 5 % |
| Behave-key coverage | 100 % | 100 % (incl. `ai.suggestion`) | 100 % | 100 % |
| **Judge sensitivity** (planted defects caught) | – | ≥ 90 % | ≥ 90 % | ≥ 95 % |
| **Gold answers passing** | – | ≥ 80 % | ≥ 90 % | ≥ 90 % |
| Judge split (votes disagree) | – | measured | ≤ 20 % | ≤ 10 % |
| Skill fired but not applied | – | measured | ≤ 20 % | ≤ 10 % |
| **κ, second judge from another model family** (Ollama) | – | measured | ≥ 0.60 | ≥ 0.60 |
| **κ, human labels** (≥ 20 verdicts) | – | – | – | ≥ 0.60 |
| Runs per case | 3 | 3 | 5 | 5 |
| Usability: task success / SUS (with plugin) | – | – | – | ≥ 78 % / ≥ 68, both above the variant without |
| Extra cost per lift point | 0.001 USD | ≤ 0.05 USD | = | = |
| Longest SKILL.md body | 162 lines | ≤ 500 | = | = |

What each version is about:

- **1.10.1**: judge checks and the local second judge (PR 8, which brings 1.10.0 `ai.suggestion`),
  plus the fixes for negative- and zero-lift cases (PR 9). Goal: the worst-case gate passes and the
  judge itself is checked before its numbers are trusted.
- **1.11**: reliability. Five runs per case, the second judge agrees with the first, no stuck case.
  Second cases for the costliest keys (`action.danger`, `action.undo`, `form.dirtyGuard`,
  `field.invalid`, `status.conflict`, `dialog.close`).
- **2.0**: people, not only judges. Human partners label verdicts (κ) and test screens built with and
  without the plugin (dimension 5 in `evals/README.md`).

## Open items

In order:

1. Merge PR 8 (judge checks, Ollama second judge, 1.10.0 `ai.suggestion`).
2. Merge PR 9 after it gets the 1.10.1 version bump on top of PR 8.
3. Re-run the 31 cases PR 9 changed, plus the new probe and negative cases; then the scorecard over
   all result files. Decide 1.10.1 with the ship rule above.
4. Human partner review with Berlin organisations: ABSV (blind and partially sighted people),
   Gehörlosenverband Berlin (deaf people, German Sign Language), Mosaik (Easy Language test
   groups). The outreach draft waits for the maintainer's signature and a decision on compensation.
   Needed for the 2.0 human-label and usability targets.
