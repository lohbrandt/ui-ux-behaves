# AGENTS.md

Instructions for any AI coding agent (Codex, Cursor, Gemini CLI, GitHub Copilot, Claude Code,
OpenCode, Qwen Code and others) that uses or works on UI/UX Behaves. The suite is plain Markdown in
the open [Agent Skills](https://agentskills.io/specification) format; nothing in it depends on one
vendor or model.

## Human first

These rules are written for people, not for machines: they exist for the person who uses
the screen, not for the AI that builds it.

Above every other rule: **the person comes before the system, the metric and the technology.**
When rules, goals or constraints conflict, choose what serves the person using the screen. The
full principle is at the top of `skills/ui-ux/SKILL.md`.

## Using the suite

When a page, flow, table, form, dialog, tabs, notification, chart, date input or setting is
planned, built, reviewed or written up as a ticket:

1. Read `skills/ui-ux/SKILL.md` first. It is the entry point: required states for every
   container, the behave keys, the principles and the acceptance-criteria forms.
2. Then read the sub-skill that fits the screen, as listed in the entry skill's table:
   `ui-ux-table`, `ui-ux-form`, `ui-ux-date`, `ui-ux-active`, `ui-ux-passive`, `ui-ux-tabs`,
   `ui-ux-dialog`, `ui-ux-chart` (each `skills/<name>/SKILL.md`).
3. Open a file under `skills/ui-ux/references/` only when the skill you are following points to
   it. Paths in a skill are relative to that skill's folder; `../ui-ux/...` points to the entry
   skill next to it.
4. For a full procedure, follow the reference file: review a screen (`review.md`), walk through a
   task (`walkthrough.md`), audit source patterns (`audit.md`), check copy for stutter
   (`copy-check.md`).

Ground rules that hold everywhere:

- Human first: the person comes before system, metric and technology (see above).
- Speak in behave keys (`table.noResults`, `field.invalid`) and token roles ("error colour"),
  never in the components of one design system. Components come only from the project's
  design-system mapping (`skills/ui-ux/references/design-system-mapping.md`, filled in per
  project).
- Rules set a safe default that the person can switch; they never ban an option.
- Use your own file search and read tools. The suite runs no code, sends no data and calls no
  external service.
- Write UI copy in the language of the product. The rules are in English; their wording examples
  show the intent, not the only allowed text.

## Installing in an agent

All nine folders under `skills/` belong together, because the sub-skills point to the entry
skill's references. Copy or link them side by side into the skills folder your agent reads, for
example `.agents/skills/` in a project or `~/.agents/skills/` for your user (read by Codex,
Gemini CLI, Cursor and others). See the README for each tool.

An agent without skill support can still use the suite: point it to this file, or add a line such
as "For UI work, follow `skills/ui-ux/SKILL.md` from UI/UX Behaves" to the project's own
`AGENTS.md`.

## Working on this repository

- A new behave key goes into the sub-skill table, `skills/ui-ux/references/behave-catalog.md`,
  the mapping template and `examples/design-system-mapping.carbon-react.md`, plus an eval case
  under `evals/<case>/` with an entry in `evals/scorecard.json`.
- The version lives in `.claude-plugin/plugin.json`; bump it for rule changes, not for
  evals-only changes.
- Run `python3 tools/check_skills.py` before a pull request: it checks the skills against the
  Agent Skills format and that every reference path resolves.
- Pull requests target the `develop` branch.
- Keep one source of truth: link to a rule instead of copying it into another file.
