# Roadmap

How UI/UX Behaves gets better: one measured round at a time. Every number here comes from
`tools/scorecard.py` (definitions and thresholds in [`evals/README.md`](evals/README.md)).

## The cycle

Every version goes through the same five steps. One round at a time, never several in parallel.

1. **Measure.** The eval runs overnight on the maintainer's Mac, then `tools/scorecard.py --gate`.
   The whole suite runs only at a release gate. Between releases, only the changed cases run (see Cost).
2. **Analyze and prioritize.** Read the scorecard, pick the few cases or rules that cost the most.
3. **Improve.** One pull request for the round, with the expected effect on named metrics.
4. **Review and merge.** The maintainer reviews and merges.
5. **Re-measure.** Re-run the changed cases, with local checks first, and compare with the last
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
| Runs per case | 3 | 3 | 3, 5 for borderline cases | 3, 5 for borderline cases |
| Usability: task success / SUS (with plugin) | – | – | – | ≥ 78 % / ≥ 68, both above the variant without |
| Extra cost per lift point | 0.001 USD | ≤ 0.05 USD | = | = |
| Longest SKILL.md body | 162 lines | ≤ 500 | = | = |

What each version is about:

- **1.10.1**: judge checks and the local second judge (PR 8, which brings 1.10.0 `ai.suggestion`),
  plus the fixes for negative- and zero-lift cases (PR 9). Goal: the worst-case gate passes and the
  judge itself is checked before its numbers are trusted.
- **1.11**: reliability. Five runs for borderline cases (see Cost), the second judge agrees with the first, no stuck case.
  Second cases for the costliest keys (`action.danger`, `action.undo`, `form.dirtyGuard`,
  `field.invalid`, `status.conflict`, `dialog.close`).
  1.11.0 also brings masters group 10, "At your own pace" (older people, newcomers, careful
  users): seven keys (`touch.target`, `control.visible`, `change.familiar`, `time.ownPace`,
  `message.genuine`, `flow.steps`, `help.trustedPerson`) with six new cases (`touch-target`,
  `change-familiar`, `time-own-pace`, `message-genuine`, `flow-steps`, `help-trusted-person`).
  They have no earlier measurement: their first run is their baseline (6 cases × 3 runs ×
  0.23 USD ≈ 4 USD), and they stay out of the comparison with 1.9.0.
- **2.0**: people, not only judges. Human partners label verdicts (κ) and test screens built with and
  without the plugin (dimension 5 in `evals/README.md`).

## Cost

We are a small association with little money. Every round is planned against a budget, and local
models do everything they can before a paid run.

**Where the money goes.** The 1.9.0 run cost 34 USD: 19.60 USD for the runs with the plugin, 14.65 USD
for the runs without it, and only 0.38 USD for the judge. So almost all the cost is Claude doing the
task. A local judge alone saves very little, but cutting paid runs saves a lot. One run costs about
0.13 USD with the plugin and 0.10 USD without it. Sonnet as judge (from round 5) adds about 0.005 USD
per run, about 1.50 USD per full run.

**Rules**

1. **Budget per round.** An improvement round may spend up to 15 USD on paid runs. A release run may
   spend up to 40 USD. The pull request states the estimate: cases × runs × 0.13 USD (with the
   plugin) plus 0.10 USD per run without it.
2. **Re-run only what changed.** After an improvement PR, run only the cases whose skill, prompt or
   rubric changed (`--case <glob>`), plus their probes. The full suite runs only at a release gate or
   after a model change.
3. **Reuse the baseline.** When a round changes only skill files, and not prompts or rubrics, the
   runs without the plugin cannot change. Run those cases with `--ablation none` and score them
   against the last runs without the plugin, which saves about 40 % (`tools/scorecard.py` keeps the
   earlier baseline arm when the newer result file has none). A changed prompt or rubric, or a
   new model, needs a fresh baseline.
4. **Local first.** Before any paid run, the local Ollama model (M5 Max) checks the change: it
   checks the diff, the rubric criteria against the rule, and the gold, defect and trivial probe
   answers. It is also the second judge for κ. It never replaces the Claude runs, because the
   plugin under test runs in Claude.
5. **Five runs only where they matter.** Three runs is the default. Only cases at 33 % or 67 % get
   two more runs before a decision, not the whole suite.
6. **Track it.** Every scorecard reports the extra cost per lift point (gate ≤ 0.05 USD) and the
   round's total spend, and the release notes of a version state both.

| Kind of run | Scope | Expected cost |
|---|---|---|
| Local check (Ollama) | diff, rubrics, probes | 0 USD |
| Improvement round | changed cases only, 3 runs, baseline reused where allowed | ≤ 15 USD |
| PR 9 re-run (31 changed cases, prompts changed so both arms) | 31 × 3 × (0.13 + 0.10) | ≈ 21 USD, an exception because the prompts changed |
| Release gate | full suite, 3 runs, plus 2 more runs for borderline cases | ≤ 40 USD |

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
