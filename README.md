# UI/UX Behaves

A rule suite for planning, building, and reviewing UI screens: tables, forms, date inputs,
user actions, system feedback, tabs, and dialogs. It is design-system-agnostic and
agent-agnostic: the skills follow the open [Agent Skills](https://agentskills.io/specification)
format and work in Codex, Cursor, Gemini CLI, GitHub Copilot, Claude Code and other agents.
Any agent starts at [`AGENTS.md`](AGENTS.md).

## Human first

These rules are written for people, not for machines: they exist for the person who uses
the screen, not for the AI that builds it.

The one rule above all others: **the person comes before the system, the metric and the
technology.** The person decides and the software suggests; a screen is done when people can use
it, not when a metric rises; errors are the system's job, never the person's fault; and nobody is
left out. Every other rule in the suite serves this one (`skills/ui-ux/SKILL.md`).

## Purpose

UI/UX Behaves provides rules for the states that a screen can be in and for how those states
should be handled. It is intended for products that users rely on — for example counselling,
social work, public services, health, education, and the internal tools used by their staff —
and applies to any similar software.

The rules are grounded in established human-factors research: Don Norman (signifiers, mapping,
feedback), Jakob Nielsen's ten usability heuristics, the Gestalt principles, and UX writing.
Each principle provides a check question and links to the original text; each heuristic notes
where in the suite it is applied. A cognitive walkthrough covers learnability step by step from
a newcomer's view. Two further groups cover sound (used sparingly, with silence as the default)
and respect (no deceptive patterns).

A seventh group makes sure that no message leaves people stranded: every hint, warning and error
says what happened, what to do now and what is kept, offers a way forward and is written in a
calm, blame-free tone. Help increases with the difficulty, up to a person to ask. The pattern
rests on published research from Stanford (wise feedback, computers as social actors, the
behaviour model) and Harvard (scarcity and attention, operational transparency, small wins,
psychological safety); each study is cited with what the suite takes from it in
`skills/ui-ux/references/helpful-feedback.md`.

An eighth group makes sure nobody is left out because they cannot see or hear well: image
descriptions are asked for at the image while it is added (not at the end or in advanced
settings), speech gets reviewed captions with speakers and sounds, audio a transcript, no signal
relies on one sense, help and sign-in work without a phone call or picture puzzle, and the
person's text size, zoom, contrast and colour settings win. Machines may draft descriptions and
captions; people check them. It rests on peer-reviewed accessibility research (Twitter image
descriptions, alt-text authoring tools, captions, sound awareness for deaf and hard-of-hearing
people, low-vision computer use), cited in `skills/ui-ux/references/seeing-and-hearing.md`.

A ninth group keeps people in charge where an AI suggests a decision: for decisions that matter,
the person forms their own view first and the suggestion follows, marked as AI, with its basis and
the difference to the person's answer; accepting is explicit and undoable, and each person can
choose to see suggestions right away. It rests on Harvard research on over-reliance on AI
(cognitive forcing functions, contrastive explanations, adaptive support), cited in
`skills/ui-ux/references/masters.md`.

A tenth group is for people who take their time: older people, newcomers, anyone who taps
carefully and reads every word. Touch targets are large enough for an unsteady finger, every
action has a visible control with a word on it instead of a hidden gesture, names and places
survive an update, no clock runs against the person, the product's own messages can be told from a
scam, long tasks come in named steps that can wait, and a trusted relative gets their own access
instead of the password. There is no separate "senior mode": the safe behaviour is the default and
each person can switch to denser or faster. It rests on the W3C's work on older users and on
cognitive accessibility and on peer-reviewed research (icons, learning and target sizes for older
adults, phishing, dark patterns, family helpers in banking), cited in
`skills/ui-ux/references/own-pace.md`.

## What it does and does not do

- **Does:** Tell a design system which state to show, when.
- **Does not:** Replace a design system. It names the state, not the component; the mapping to
  concrete components is done separately.
- **Scope:** It is an instruction and reference suite. The plugin consists of Markdown and JSON —
  instructions, references, and examples. It executes no code of its own, sends no data, and
  calls no external service. The repository also holds a maintainer script for the evals
  (`tools/scorecard.py`) and the axe-core checks below (`tools/axe/`); the plugin never loads or
  runs them.

## Automated checks (ACT rules and axe-core)

Where a rule names something a machine can measure, the suite also ships it as a W3C
[ACT rule](https://www.w3.org/TR/act-rules-format-1.1/) in `act-rules/` and as a custom
[axe-core](https://github.com/dequelabs/axe-core) rule in `tools/axe/uxb-axe-rules.js`, so a
product's own test suite can check it on every build. The first three cover the tenth group:
targets of at least 44 × 44 CSS px (`touch.target`), a visible word on every button and link, and
no control that appears only on hover (both `control.visible`). Each ACT rule carries passed,
failed and inapplicable test cases; `node tools/axe/run.js` runs them against the axe checks.
See `act-rules/README.md`.

## Core concept

Every state a screen can be in gets a **behave key** of the form `context.state[.severity]`,
for example `table.noResults`, `field.invalid`, or `action.undo`. Each key is positioned on
three axes (phase, semantics, trigger) and comes with a rule, a typical trap, accessibility
requirements, and behaviour on narrow screens.

The suite never names components. A design-system skill maps each key to a component once
(`references/design-system-mapping.md`), so switching design systems means replacing one
mapping file rather than the rules. A filled-in mapping for IBM Carbon with React ships in
`examples/design-system-mapping.carbon-react.md`.

## Skills

| Skill | Use it when |
|---|---|
| `ui-ux` | Entry point: planning or reviewing any page or flow, writing acceptance criteria, covering missing states, text size, zoom and contrast |
| `ui-ux-table` | Lists and tables: empty vs. no results, filters, selection, bulk and row actions |
| `ui-ux-form` | Forms and fields: validation timing, errors, toggles, unsaved changes, autosave, media that pauses by default while people write, image descriptions and captions asked for where media is added |
| `ui-ux-date` | Dates, times, ranges, presets, blocked days, time zones |
| `ui-ux-active` | User actions: delete, send, confirm, undo, "Warn, but Recover", AI suggestions where people decide first |
| `ui-ux-passive` | System feedback: loading, saving, dismissible hints and the page's hint collector, the notification bell, error messages that help, stale data, conflicts, offline, no signal by one sense alone, help without a phone call |
| `ui-ux-tabs` | Tabs: when to use them, URL state, dirty and invalid tabs, overflow |
| `ui-ux-dialog` | Modals and side panels: when a dialog is right, focus, nesting, closing |
| `ui-ux-chart` | Charts and key figures: which form, axis from zero, legends, data palette, table alternative, no personal data |

## Evals

Each rule added since 1.7.0 has an eval case under `evals/<case>/` (`prompt.md` with a realistic
request, `graders/` with a check that the right sub-skill was loaded and a rubric for the rule).
Negative cases (`evals/neg-*`) check that the suite stays out of requests it has nothing to say
about. Today they run with `claude plugin eval .` (Claude Code); it compares against a run without the plugin.

`evals/README.md` defines how the skills are measured: skill lift with and without the plugin,
trigger recall and false triggers, coverage of the behave catalogue, rubric depth, grader
agreement and checks of the LLM judge itself (gold, defective and trivial probe answers), usability of the screens built with it, and cost, each with formula, data source and
threshold, grounded in SkillsBench and related research. `tools/scorecard.py` turns the eval
results into that scorecard and can act as a gate in CI.

To check that the skills work outside Claude, `tools/agent_check.py` plays a plain Agent Skills
client with a local [Ollama](https://ollama.com) model: it picks skills from their descriptions,
answers each case with and without them, and a judge model from another family grades both with
the case's rubric. It costs nothing but local compute and reports routing accuracy, pass rate and
lift; the JSON file keeps every answer and the judge's reasons.

### Tested models

Measured on 2026-12-19 with `tools/agent_check.py` on one Apple M5 Max (48 GB), all local via
Ollama, judge `gemma4:26b-mlx`, one vote per answer. "Picks the skill" covers all 55 cases where
the suite should fire; "stays out" covers the 12 cases where it should not. The full cases are 10
everyday cases (buttons, form validation, table states, date of birth, delete dialog, tabs with
unsaved input, chart, offline, zoom, own pace).

| Model (origin) | Picks the skill | Stays out | Full cases with skills | Without skills |
|---|---|---|---|---|
| `qwen3.8:27b` (China) | 55 / 55 | 12 / 12 | 9 / 9 passed | 3 / 8 passed |
| `gpt-oss:20b` (USA) | 51 / 55 | 12 / 12 | not run | not run |
| `glm-4.7-flash` (China) | 51 / 55 | 2 / 12 | no result: over 15 minutes per answer | not run |
| `mistral:7b` (France) | 50 / 55 | 0 / 12 | 0 / 9 passed | not run |

What this says: a model from about 20 to 27 billion parameters applies the rules well outside
Claude. A 7-billion model picks the right skill but cannot hold the rule text: it repeats the
steps from `AGENTS.md` and then builds what the rules rule out (an "Are you sure? Yes/No" dialog,
a toast instead of a lasting confirmation). Small models also load the suite for unrelated tasks
(SQL, Helm). One result missing in a row (a judge timeout) is left out of its count, so the
numbers per row can differ. Small samples: treat them as a first signal, not a benchmark.

## Procedures

Four procedures live as reference files in the entry skill (`skills/ui-ux/references/`), so every
agent can run them; in Claude Code they are also commands.

| Procedure (Claude Code command) | What it does |
|---|---|
| `review.md` (`/ui-ux-behaves:review`) | Reviews a page, component, URL, or screenshot against the behaviours and the master principles; returns findings with severity, term, and fix, plus acceptance criteria |
| `walkthrough.md` (`/ui-ux-behaves:walkthrough`) | Runs a cognitive walkthrough of one task from a newcomer's view: four questions per step, a recording sheet per step, findings, and acceptance criteria |
| `audit.md` (`/ui-ux-behaves:audit`) | Counts source patterns that break behaviours (spinner over an area, toggle inside a submitted form, disabled submit, "Are you sure?") and keeps them from growing against a baseline |
| `copy-check.md` (`/ui-ux-behaves:copy-check`) | Finds stuttering copy — the same word repeated in elements close together on screen — and rewrites the block |

The audit patterns come from a plain JSON config; `examples/audit-config.carbon-react.json`
is a starting point for IBM Carbon with React. The same config can run as a check in CI.

## In practice

A first field report: a prototype that explains a treatment cost plan to patients on their phone,
checked with `walkthrough`, `copy-check` and `review` over four rounds in December 2026
(`examples/field-report-cost-estimate.md`, anonymised). The early rounds, with version 1.6.0, found
what patients pay themselves hidden at the bottom of the page, a success message on top of "Send", and an error
text that pushed "Apply" away just as people tapped it. Checked again with 1.13.1, the newer rules
found three things the old version had missed: messages with "Undo" that left after 10 seconds
(`time.ownPace`), typed values that were lost on reload (`form.dirty`, `form.autosave`) and tap
targets below 44 px (`touch.target`). Three eval cases were written from these findings. The report
itself names what is still missing: a test with real patients.

## Requirements

- An AI agent that reads Agent Skills (`SKILL.md`), or any agent that can read Markdown files from
  the project.
- A design system to map behave keys to. A mapping file is required before applying the rules;
  use `skills/ui-ux/references/design-system-mapping.md` or start from `examples/`.

## Installation

The nine folders under `skills/` belong together: install all of them side by side, because the
sub-skills point to the entry skill's references.

**Claude Code** — as a plugin, one command at a time:

```
/plugin marketplace add lohbrandt/ui-ux-behaves
```

After that reports success:

```
/plugin install ui-ux-behaves@ui-ux-behaves
```

**Codex, Cursor, Gemini CLI and other agents that read `.agents/skills/`** — clone the repository
once and link the skills into your user folder (or into `.agents/skills/` of one project):

```
git clone https://github.com/lohbrandt/ui-ux-behaves.git
mkdir -p ~/.agents/skills
for d in ui-ux-behaves/skills/*/; do ln -s "$PWD/$d" ~/.agents/skills/; done
```

`git pull` in the clone updates every agent at once. Codex reads `.agents/skills/` in the project
and `~/.agents/skills/` ([docs](https://developers.openai.com/codex/skills/)), Gemini CLI reads the
same folders next to `.gemini/skills/` ([docs](https://geminicli.com/docs/cli/skills/)), Cursor
next to `.cursor/skills/` ([docs](https://cursor.com/docs/context/skills)). For GitHub Copilot in
VS Code, see its [skill locations](https://code.visualstudio.com/docs/copilot/customization/agent-skills).
If your tool copies instead of linking, copy all nine folders.

**Agents without skill support** — add one line to the project's own `AGENTS.md` (or the rules
file your agent reads): "For UI work, follow `skills/ui-ux/SKILL.md` from UI/UX Behaves at
<path>", with the path to your clone.

Check the skills after a change with `python3 tools/check_skills.py` (standard library only).

## Usage

Ask your agent to plan, build, or review a screen, for example:

- "Review the settings page against the UI/UX rules."
- "Write acceptance criteria for the invoice list."

The agent loads the entry skill and the matching sub-skill from their descriptions. To connect
your design system, copy `skills/ui-ux/references/design-system-mapping.md` into your
design-system skill and fill in the component for each key, or start from the Carbon example in
`examples/`. Then ask the agent to check the mapping against the catalogue.

## Data and privacy

The skills, commands and references are only Markdown and JSON: instructions, references, and
examples. The plugin runs no code of its own, sends no data, and calls no external service. The
eval scorecard script in `tools/` is for maintainers, reads local result files only, and is not
loaded by the plugin.

## License

MIT. See `LICENSE`.

This project is community-maintained and is not affiliated with Anthropic.