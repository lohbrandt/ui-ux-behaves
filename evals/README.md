# Evaluation scheme

How good are the UI/UX Behaves skills, measured rather than felt? This scheme treats each skill
like a component under test: a fixed catalogue of eval cases, a run **with** and **without** the
plugin, and a scorecard with thresholds. It answers six questions:

| Question | Dimension |
|---|---|
| Does the skill make answers better? | 1 Functionality |
| Does it load when it should, and only then? | 2 Triggering |
| How much of the suite is tested? | 3 Breadth |
| How hard and how reliable are the tests? | 4 Depth |
| Do screens built with it work better for people? | 5 Application |
| What does it cost? | 6 Cost |

Run it with `claude plugin eval` and `tools/scorecard.py` (section "Running").

## Research basis

| Source | What this scheme takes from it |
|---|---|
| SkillsBench (Li et al., 2026; led by BenchFlow and UC Berkeley, 78 authors, among them 3 from Stanford and others from CMU, Oxford, Princeton, UT Austin and more; [arXiv 2602.12670](https://arxiv.org/abs/2602.12670), tasks and skills on [GitHub](https://github.com/benchflow-ai/skillsbench)) | Paired runs with and without skills; pass rate, **skill lift** Δ and **normalized gain** g reported together; 5 runs per task; negative-lift tasks are a finding, not noise (16 of 84 tasks); focused skills beat exhaustive ones (“comprehensive” skills: −2.9 pp); self-written skills give no gain, so cases are written by people |
| Evaluating Skills, Not Just Agents (NVIDIA, 2026; [arXiv 2608.20614](https://arxiv.org/abs/2608.20614)) | Skill lift as the main signal; static quality scores barely predict live lift (ρ ≈ 0), so file checks are hygiene, not quality; lift shrinks as the base model gets stronger, so re-measure the baseline on every model change; many visible skills make routing worse, so triggering is measured on its own |
| From Anatomy to Smells: SKILL.md (2026; [arXiv 2607.01456](https://arxiv.org/abs/2607.01456)) | 99 % of real SKILL.md files have at least one authoring smell; static lint is useful but not a score |
| Agreement Without Alignment (2026; [arXiv 2610.13303](https://arxiv.org/abs/2610.13303)) | Sharpening a rubric raises agreement between LLM judges but not with human experts; a small set of human labels decides. Hence grader agreement is measured against a second, independent grader, preferably a person |
| The Shelf Life of LLM Findings (Queen & Zou, Stanford, 2026; [arXiv 2612.14811](https://arxiv.org/abs/2612.14811)) | 78 % of 50 published LLM findings expired or weakened within two years, but judge **self-preference grew** (≈ 2.4× the original effect) and swapping answer order flipped 62.5 % of verdicts. Hence: name the model, judge model and date with every result; the second grader is not a Claude model |
| The Coin Flip Judge? (Yagubyan, 2026; [arXiv 2606.13685](https://arxiv.org/abs/2606.13685)) | Identical repeated judging flips 13.6 % of pairwise verdicts; about 11 samples recover a stable majority. Hence the judge-vote split rate |
| Reliability without Validity (Norman, Rivera, Hughes, UC Berkeley, 2026; [arXiv 2606.19544](https://arxiv.org/abs/2606.19544)) | Raw agreement overstates chance-corrected κ by 33–41 pp; high test–retest stability can hide position bias. Hence κ, not raw agreement, and stability measured next to validity |
| A Judge Should Know What Changed (Chen et al., 2026; [arXiv 2608.24419](https://arxiv.org/abs/2608.24419)) | Judges are far more invariant than sensitive: a minimal edit that breaks the construct often keeps the verdict. Hence the **defect probes** |
| Agentic Benchmark Checklist (Zhu et al. with Liang, Stanford; Zaharia, Berkeley; Kang, UIUC; NeurIPS 2025; [arXiv 2507.02825](https://arxiv.org/abs/2507.02825)) | Benchmark flaws overstate results by up to 40 %; a do-nothing agent scored 38 % on τ-bench. Hence **gold probes** (the task can be passed) and **trivial probes** (a generic answer cannot) |
| Demystifying Agent Skills (Jiang et al., Princeton, Stanford and others, 2026; [arXiv 2608.14036](https://arxiv.org/abs/2608.14036)) | Skills help through procedural anchoring, but add a failure of their own: loaded and then ignored or misapplied (10 % of skill runs vs. 0.8 %). Hence “fired, answer failed” |
| Measuring what matters (Koyejo, Truong et al., Stanford HAI, COLM 2026; [arXiv 2605.17173](https://arxiv.org/abs/2605.17173), [Stanford Report](https://news.stanford.edu/stories/2026/09/ai-benchmarking-measurement-research)) | Across 56 benchmarks, scores often do not measure the property they are named after. Hence every case names its behave keys, and probes check that the rubric tracks the rule, not the wording |
| Who Validates the Validators? (Shankar et al., UC Berkeley, UIST 2024; [DOI](https://doi.org/10.1145/3654777.3676450)) | Criteria drift: people only find their criteria while grading real outputs. Hence rubrics are fixed after reading real answers and changed in their own commits |
| HELM (Liang et al., Stanford CRFM, 2022; [arXiv 2211.09110](https://arxiv.org/abs/2211.09110)) | Holistic evaluation: several metrics side by side (accuracy, robustness, efficiency …) and a scenario × metric grid instead of one number |
| Hake (1998), normalized gain | g = (post − pre) / (1 − pre) |
| Landis & Koch (1977) | κ ≥ 0.61 reads as “substantial” agreement |
| Feinstein & Cicchetti (1990), [High agreement but low kappa I](https://doi.org/10.1016/0895-4356(90)90158-L), *J Clin Epidemiol* 43(6) | The kappa paradox: when almost every verdict falls on one side, κ is low even at high raw agreement. Hence the 2 × 2 table and both arms in the label sheet |
| Gwet (2008), [Computing inter-rater reliability … in the presence of high agreement](https://doi.org/10.1348/000711006X126600), *Br J Math Stat Psychol* 61 | AC1, a chance-corrected agreement that stays stable at high prevalence; reported next to κ |
| Anthropic, [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) | Evaluation-driven development with a no-skill baseline; SKILL.md body under 500 lines; description at most 1,024 characters |
| MeasuringU, [10 benchmarks for UX metrics](https://measuringu.com/?p=138) | Average task completion 78 % (over 1,100 tasks); average SUS 68 (500 datasets) |
| ISO 9241-11; Brooke (1996), SUS | Usability as effectiveness, efficiency and satisfaction; the System Usability Scale |

## Terms

- **Case**: one directory `evals/<case>/` with `prompt.md` (a realistic request) and `graders/`.
- **Run**: one agent attempt at a case. The CLI runs each case 3 times by default; use `--runs 5`
  like SkillsBench.
- **Arm**: `with` (plugin loaded) or the no-plugin baseline arm, both from one
  `claude plugin eval` call with `--ablation with-without` (the default for a plugin path).
- **Pass**: the run's scored graders pass (here the `criteria.md` rubric, an LLM judge).
- **Trigger grader**: `graders/skill.md`, a `tool_used: Skill` check. Under ablation the CLI marks
  it *with-only*: it reports whether the skill fired and is left out of the score. That is exactly
  what the triggering metrics need.
- **Probe**: a case `evals/probe-<case>-<kind>/` that makes the agent repeat a fixed answer and
  grades it with a copy of `<case>`'s rubric. It tests the judge, not the skill (section 4).
- **`evals/scorecard.json`**: one entry per case: whether a skill should fire (`expect`), which
  sub-skill (`skill`), which behave keys it tests (`keys`), its kind (`core`, `edge`, `negative`,
  `near-miss`) and the contexts it covers (`contexts`); for a probe, `expect: probe`, the case it
  probes (`probe_of`) and its kind (`probe`). The prompt frontmatter cannot hold these
  fields, so they live here. The same file holds the thresholds and which of them are gates.

## 1 Functionality

| Metric | Formula | Data | Threshold |
|---|---|---|---|
| Pass rate with | P_with = passed runs / runs, `with` arm, positive cases | `arms.with[].passed` | ≥ 80 % |
| Pass rate without | P_without, same for the baseline arm | baseline arm | report only |
| **Skill lift** (gate) | Δ = P_with − P_without, per case, then the mean over cases | both arms | suite mean ≥ +15 pp |
| Worst case lift (gate) | min over cases of Δ | both arms | ≥ −20 pp |
| Normalized gain | g = Δ / (1 − P_without); undefined when P_without = 1 | both arms | report only |
| Fired, answer failed | with-arm runs where the expected sub-skill fired and the answer failed / runs where it fired | trigger grader + pass, `with` arm | ≤ 20 % (report) |

Read Δ and g together: 90 → 95 % and 10 → 55 % both give g = 0.5. The suite threshold of +15 pp
follows the average SkillsBench lift for curated skills (+16.6 pp). The worst-case threshold allows
one unlucky run out of five; a case that stays below it is a finding: the skill gives conflicting or
superfluous guidance for that request, or the model already knows it (then the case or the rule can
go). “Fired, answer failed” separates a skill that loaded and was ignored or misapplied from one that
never loaded: the first is a wording problem in the skill, the second a triggering problem. Intervals: Wilson for pass rates, normal approximation for Δ (runs pooled).

## 2 Triggering

| Metric | Formula | Data | Threshold |
|---|---|---|---|
| **Recall** (gate) | runs where the expected sub-skill fired / runs of positive cases | trigger grader, `with` arm | ≥ 90 % |
| **False trigger rate** (gate) | runs where any `ui-ux*` skill fired / runs of negative cases | trigger grader of `neg-*` cases | ≤ 5 % |
| Precision | TP / (TP + FP) | both | report only (depends on the case mix) |

Each positive case's trigger grader names one sub-skill (`ui-ux-passive` …), so recall here already
counts routing: the right sub-skill, not just any. Negative cases (`neg-*`) use `min: 0, max: 0` and
match every `ui-ux*` skill. `neg-css-grid` is a near miss: front-end, but not about states of a
screen. Each sub-skill has its own near miss, a request that uses its words without being about a
screen (`neg-form-iban-check`: an IBAN checksum on the server; `neg-tabs-editorconfig`: tabs versus
spaces; `neg-chart-helm`: a Helm chart …); `near` in `scorecard.json` names the sub-skill it tempts.
With twelve negative cases (60 runs at `--runs 5`) the false trigger rate is gated at 5 %; three
stray runs fail it.

## 3 Breadth

| Metric | Formula | Data | Threshold |
|---|---|---|---|
| Behave-key coverage | keys with ≥ 1 positive case / keys in the catalogue | `scorecard.json` `keys` × `behave-catalog.md` | ≥ 50 % (goal 80 %) |
| Sub-skill coverage | sub-skills with ≥ 1 positive case / sub-skills in the catalogue | `scorecard.json` `skill` | 100 % |
| Context coverage | contexts with ≥ 1 case / listed contexts | `scorecard.json` `contexts` | ≥ 70 % |

Contexts are the situations the rules promise to handle: `desktop`, `narrow`, `keyboard`,
`screen-reader`, `reduced-motion`, `zoom`, `touch`. Since 1.11.0 every one of the 111 keys has at
least one positive case (55 cases over all nine sub-skills, 44 % of them edge cases). One case may
test several related keys (for example `table.loading`, `table.empty`, `table.noResults` and
`table.loadError` together); a case that bundles keys still scores as one pass or fail.

## 4 Depth

| Metric | Formula | Data | Threshold |
|---|---|---|---|
| Rubric points | numbered criteria in the case's `type: llm` graders | `graders/*.md` | ≥ 4 per case |
| Edge-case share | cases of kind `edge` / positive cases | `scorecard.json` | ≥ 25 % |
| **Grader agreement** (gate) | Cohen's κ between the LLM judge and a second, independent grader on the same runs | label sheet | κ ≥ 0.60 |
| Grader agreement, prevalence-robust | Gwet's AC1 on the same sheet, plus the 2 × 2 table of verdicts | label sheet | AC1 ≥ 0.60 (report) |

An edge case tests a rule where it is easy to get wrong: reduced motion, screen reader, a status
that must not be dismissible, a conflict, offline. The second grader is a person (preferred, see
“Agreement Without Alignment”) or a stronger judge model filling the same sheet. Grade at least
20 verdicts, drawn across cases. κ below 0.6 means the rubric is ambiguous: rewrite the criteria
before trusting any lift number.

κ needs fails on both sides. When nearly every verdict is a pass, κ collapses even at high raw
agreement (the “kappa paradox”, Feinstein & Cicchetti 1990): 46 joint passes and 4 split verdicts give
92 % agreement and κ = 0.00. Gwet's AC1 (Gwet 2008) corrects for chance without that collapse and is
reported next to κ, together with the 2 × 2 table, which shows the real question: does the second
grader ever fail an answer? To give κ something to measure, `--export-labels` writes both arms and the
probe runs into the sheet (column `arm`): baseline answers and defect probes bring the fails. κ stays
the gate; AC1 and the table say whether a low κ is the paradox or real disagreement.

The judge is a Claude model (`--judge-model`, default haiku), so it shares a family with the model
under test, and judges increasingly prefer answers like their own (“Shelf Life”). Therefore the
second grader is a person or a model from another family, never another Claude model; write who
graded into the sheet's `second_grader` column. The free default is a local model through Ollama
(`--second-judge`, below): it fills `second_pass` with the majority of three samples, keeps every
verdict a person already entered, and records the votes and a one-sentence reason. On a Mac with
48 GB, a model of about 27–32 B parameters fits comfortably (for example `qwen3:32b` or
`gemma3:27b`); prefer one that is not distilled from Claude. A person still checks a sample of
its verdicts, above all where it disagrees with the Claude judge. The script warns when it names a Claude model, and
when a result file does not name its judge model or uses the model under test as judge.

### Judge checks

| Metric | Formula | Data | Threshold |
|---|---|---|---|
| **Judge sensitivity** (gate) | defect and trivial probe runs that fail / all defect and trivial probe runs | `probe-*` cases | ≥ 90 % |
| **Gold probes pass** (gate) | gold probe runs that pass / gold probe runs | `probe-*` cases | ≥ 80 % |
| Judge vote splits | LLM verdicts whose independent judge votes disagree / verdicts with votes | judge votes in the result file | ≤ 20 % (report) |

Each probed case gets three probes that make the agent repeat a fixed answer, graded by a copy of
the case's rubric:

- **gold**: an answer that meets every criterion. It must pass, or the rubric asks for the impossible.
- **defect**: the gold answer with rules broken where it matters (a vanishing error toast, a kept
  “Are you sure?”, one empty state for everything). It must fail, or the judge reads the wording, not
  the rule.
- **trivial**: a generic answer (“clear feedback, accessible, consistent”). It must fail, or the
  rubric rewards talk.

Six cases are probed today (`status-save`, `form-validation`, `action-undo`, `table-states`,
`dialog-delete`, one per main sub-skill, and `view-zoom`, whose answers failed in every run with and
without the plugin). When a probe goes wrong, fix the rubric before reading any
lift. `claude plugin eval` samples the judge several times and takes the majority; where the result
file carries those votes, the script reports how often they split. A high split rate means the
verdict depends on luck: sharpen the criteria or raise the runs.

The harness judge sees only the rubric and the answer, not the task, and replies with one word
(PASS or FAIL) without reasoning first. A rubric therefore describes the end state, not the change:
“pinch-zoom works, the viewport meta has no `user-scalable=no`”, not “zoom is allowed again” or “the
removed focus ring comes back”; the judge cannot see what was there before. Keep one check per
point and no either/or branches inside a point. In round 3 the three rubrics written as changes
(`form-validation`, `table-states`, `view-zoom`) failed their gold answers (gold probes 50 %).

Before a paid probe run, check the probes for free with a local model:

```sh
python3 tools/probe_check.py                         # all probes, ollama qwen3.8:27b, 3 votes
python3 tools/probe_check.py --case view-zoom --explain   # which points the model counts as missing
python3 tools/probe_check.py --claude haiku --kind gold  # PAID, ~0.28 USD per vote; did not reproduce the harness verdicts
```

Local models are more lenient than Haiku: a probe that goes wrong locally is worth fixing first, one
that goes right locally still needs the paid run.

When a gold probe fails and the local models see nothing, bisect it with the real judge for a few
cents: copy the probe into a scratch eval dir once per variant (each point alone as the rubric, the
score line changed), and let Haiku do the copying, since the copier only repeats text:
`claude plugin eval . --eval-dir evals-bisect --model haiku --runs 1 --ablation none --no-publish
--max-cost-usd 0.40`. 23 variants cost 0.05 USD in round 4. Haiku sometimes copies the marker lines
too; that did not change the verdicts. The finding then: a one-word judge fails a point when the
answer adds a correct nuance the rubric does not name (an exception, a narrower list, “again”).
Name such nuances in the rubric, and keep gold answers in the end state.

The judge model matters more than any wording. In round 4, with the same rubrics and answers, Haiku
gave the form-validation and view-zoom gold probes 1 of 6 and 2 of 6 passing votes, and its votes on
single points looked like coin flips. Sonnet as judge (`--judge-model sonnet`) gave 63 of 63 votes
the expected way on gold, defect and trivial probes, at about 0.005 USD per run instead of 0.0003 (the
agent run costs 0.06–0.13 USD either way). Results judged by different models are not comparable:
switch the judge only together with a full run, and note it in the result.

## 5 Application

The first four dimensions measure the *answer* (a spec, acceptance criteria, a review). This one
measures the *screen* built from it, with people. Build a flow twice, with and without the plugin,
and test both with 5 to 8 participants per variant (more for tight intervals).

| Metric | Formula | Data | Threshold |
|---|---|---|---|
| Task success | successful attempts / attempts | sessions CSV | ≥ 78 % and above the `without` variant |
| Time on task | median seconds, successful attempts only | sessions CSV | below the `without` variant |
| Error rate | errors per attempt | sessions CSV | below the `without` variant |
| SUS | mean System Usability Scale score (0–100) | sessions CSV | ≥ 68 (average), goal ≥ 80 |

Template: `evals/usability/sessions.template.csv`, one row per attempt (`participant, task, variant,
success, time_seconds, errors`) and one row per participant and variant with only `sus`.

## 6 Cost

| Metric | Formula | Data | Threshold |
|---|---|---|---|
| Extra cost per run | mean `costUsd` with − without | both arms | report only |
| Extra time and turns | mean `durationSeconds` and `turns`, with − without | both arms | report only |
| Cost per lift point | extra cost per run / (Δ in pp) | both arms | ≤ 0.05 USD (project choice) |
| SKILL.md size | body lines, ≈ tokens (bytes / 4), description characters | `skills/*/SKILL.md` | ≤ 500 lines; description ≤ 1,024 chars |

Size is hygiene: SkillsBench shows that exhaustive skills lose their lift, but a short file is not
better by itself.

## Gates

`scorecard.json` lists the gates: suite lift, worst-case lift, recall, false trigger rate, grader
agreement, judge sensitivity and gold probes. The two probe gates come first in reading order: a judge
that passes defective answers or fails gold ones makes every lift number meaningless. `tools/scorecard.py --gate` exits with 1 when a measured gate fails (add `--strict` to
also fail on an unmeasured gate). Breadth, depth, application and cost are reported and tracked, not
gated, until the catalogue has grown.

## Running

The evals run on your machine with your Claude sign-in. Sonnet is the judge from the round-5 full run on
(Steffen, 2026-12-19): it gave 63 of 63 probe votes the expected way where Haiku flipped (section 4).
Mix no results judged by Haiku into a Sonnet scorecard; earlier files are a baseline only after a
full re-run.

```sh
# 1. Positive cases, with and without the plugin, 5 runs each
claude plugin eval . --runs 5 --judge-model sonnet --json evals/results/positive.json

# 2. Negative cases: no baseline needed
claude plugin eval . --tag negative --ablation none --runs 5 --judge-model sonnet --json evals/results/negative.json

# 3. Scorecard
python3 tools/scorecard.py evals/results/positive.json evals/results/negative.json \
  --out evals/results/scorecard.md --json evals/results/scorecard.json --gate

# 4. Grader agreement: export the sheet and let a local Ollama model of another family grade it
#    (default URL http://localhost:11434, or $OLLAMA_HOST, or --ollama-url) ...
python3 tools/scorecard.py evals/results/positive.json --export-labels evals/results/labels.csv \
  --second-judge qwen3:32b
#    ... or export without --second-judge and let a person fill `second_pass` (1 or 0) and
#    `second_grader` (who graded). Then read the sheet back:
python3 tools/scorecard.py evals/results/positive.json evals/results/negative.json \
  --labels evals/results/labels.csv

# 5. Optional: usability sessions
python3 tools/scorecard.py evals/results/positive.json --usability path/to/sessions.csv
```

To save cost after a round that changed only skill files (not prompts or rubrics), re-run just
those cases with the plugin and list the result after the earlier file; the script keeps the
earlier baseline arm for any case whose newer result has none:

```sh
claude plugin eval . --case 'status-*' --ablation none --runs 3 --judge-model sonnet --json evals/results/round.json
python3 tools/scorecard.py evals/results/positive.json evals/results/round.json
```

Step 1 also runs the negative cases and the probes; that is harmless and only costs their baseline
arm. To run the probes alone: `claude plugin eval . --tag probe --ablation none --runs 3 --judge-model sonnet --json
evals/results/probes.json`, then pass that file to the scorecard as well.

Note the model and the judge model with every result (`--model`, `--judge-model`); the scorecard
prints both when the result file carries them. Findings about models and judges age within months.

`evals/results/` is ignored by git. Without result files the script still measures breadth, depth
and size.

Re-measure the baseline on every model change: lift is relative to what the model already knows,
and it shrinks when the model gets better on its own.

## Growing the catalogue

1. Key coverage is complete. Next: a second case for the keys whose trap is most costly
   (`action.danger`, `action.undo`, `form.dirtyGuard`, `field.invalid`, `status.conflict`,
   `dialog.close` …), so that a bundled case is not their only test.
2. Every new behave key brings a case (the repository rule since 1.7.0) and an entry in
   `scorecard.json` with its keys, kind and contexts. The script warns about cases without an entry.
3. Per sub-skill at least one `edge` case and one near-miss negative (`near` names the sub-skill).
4. Rubrics: four to six numbered, observable criteria, each traceable to a rule in the skill; no
   criterion that only restates the prompt. Write each as the end state with one check (section 4). Write them after reading about ten real answers (with
   and without the plugin), not before, and change them in commits of their own, so that a lift
   change can be traced to the rubric or to the skill.
5. Probes: when a rubric changes, update its probe copies (`probe-<case>-*/graders/criteria.md`).
   Add probes for a case whose lift looks too good or too bad to be true.
