# Thesis scout

Finds doctoral theses on UI/UX in open archives and proposes changes to the rules. It only
proposes: it never edits the skills. A person decides, and a change lands the usual way (pull
request against `develop`, then the evals).

Costs nothing: open archives and a local Ollama model.

## How it works

1. **Search.** OpenAlex, theses of type `dissertation` in the subfield Human-Computer
   Interaction (OpenAlex indexes university repositories worldwide), and arXiv papers whose
   comment says thesis or dissertation. Search terms come from `queries.txt` plus the terms the
   scout learned (`state/queries-learned.txt`).
2. **Only new theses.** Theses read in an earlier run (`state/seen.json`) are skipped.
3. **Read.** A local model reads each abstract next to the behave catalog and answers in JSON:
   behave key, what the thesis found, a word-for-word quote, supports / extends / contradicts /
   new, how the result was obtained, and a proposal for the rule.
4. **Check without a model.** The key must exist in the catalog (or be `new`), and the quote
   must appear word for word in the abstract. Anything else is dropped, so the model cannot
   invent evidence.
5. **Second opinion (optional).** Another local model checks whether the quote really carries
   the claim.
6. **Report.** `runs/<date-time>/report.md`, strongest evidence first (experiment and field
   study before survey, review, prototype, opinion; contradictions rank up).

## Run

```sh
python3 tools/thesis-scout/scout.py --limit 20                                   # qwen3.8:27b
python3 tools/thesis-scout/scout.py --limit 20 --check-model gemma4:26b-mlx      # with second opinion
python3 tools/thesis-scout/scout.py --limit 20 --dry-run                         # search only
python3 tools/thesis-scout/tests/test_scout.py                                   # offline tests
```

Options: `--any-field` searches all OpenAlex theses, not only HCI; `--no-arxiv`; `--no-grow`
keeps the search terms as they are; `--ollama URL` (default `OLLAMA_HOST` or
`127.0.0.1:11434`).

OpenAlex allows a small free budget without a key (about 100 searches a day, shared by everyone
on the same IP address). A free key from https://openalex.org/settings/api gives ten times that:
`OPENALEX_API_KEY=... python3 tools/thesis-scout/scout.py`. arXiv asks for one request every
3 seconds; the scout keeps to it.

## With Hermes Agent

[Hermes Agent](https://github.com/NousResearch/hermes-agent) (Nous Research) can drive the scout
with a local model: it runs the script, reads the report and explains it in plain words. The
skill is in `hermes/thesis-scout/SKILL.md`.

1. Set up Hermes with Ollama: `ollama launch hermes` (or `hermes setup`, custom endpoint
   `http://localhost:11434/v1`). Hermes needs a model with tool calling and at least 64k
   context.
2. Copy or link the skill into Hermes' skills folder:
   `ln -s "$PWD/tools/thesis-scout/hermes/thesis-scout" ~/.hermes/skills/thesis-scout`
3. Ask Hermes: "Run the thesis scout with 20 theses and tell me what it found."

The script works on its own too; Hermes is a convenient driver, not a requirement.

## Not included

ProQuest (paid). OATD and DART-Europe have no open API; much of what they list is also in
OpenAlex, which indexes the same university repositories.
