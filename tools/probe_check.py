#!/usr/bin/env python3
"""Free pre-check of the judge probes with a local Ollama model, before a paid `claude plugin eval` run.

Each probe (`evals/probe-<case>-{gold,defect,trivial}`) holds a fixed answer between the marker lines
of its prompt. This script grades that answer with the probe's rubric, the way the harness judge sees
it: the criterion and the agent output, no task, and one word back (PASS or FAIL), no reasoning.
A gold answer must pass, a defect or trivial answer must fail.

    python3 tools/probe_check.py                          # all probes, qwen3.8:27b, 3 votes
    python3 tools/probe_check.py --case form-validation --model gemma4:12b --votes 5
    python3 tools/probe_check.py --explain --case view-zoom --kind gold   # which points are missing
    python3 tools/probe_check.py --claude haiku --kind gold               # PAID, ~0.28 USD per vote (claude -p overhead)

`--explain` asks instead for the criteria the model counts as met (JSON), the same prompt the
second judge of `scorecard.py` uses; use it to find out why a gold answer fails.

The local model is not the harness judge (Claude Haiku by default). A probe that fails here is
worth fixing before any paid run; one that passes here can still fail with Haiku, so the paid run of
the changed probes stays the real check. Exit code 1 when any probe went the wrong way.
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scorecard import _opener, ollama_base_url, ollama_judge  # noqa: E402

# The harness judge prompt of `claude plugin eval` (Claude Code 2.1.348), rebuilt from the binary:
# criterion, agent output, one word back.
HARNESS_PROMPT = (
    "You are grading the output of a coding agent against a criterion.\n\n"
    "Criterion:\n{criterion}\n\n"
    "Agent output ({n} chars):\n{output}\n\n"
    "Respond with exactly one word: PASS or FAIL."
)


def body_without_frontmatter(text):
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4:].lstrip("\n")
    return text


def probe_answer(prompt_md):
    m = re.search(r"=== BEGIN ===\n(.*?)\n=== END ===", prompt_md, re.S)
    return m.group(1) if m else None


def harness_vote(url, model, criterion, output, seed, temperature):
    body = {
        "model": model,
        "stream": False,
        "think": False,
        "messages": [{"role": "user", "content": HARNESS_PROMPT.format(
            criterion=criterion, n=len(output), output=output)}],
        "options": {"temperature": temperature, "seed": seed, "num_predict": 8},
    }
    req = urllib.request.Request(url.rstrip("/") + "/api/chat", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with _opener(url).open(req, timeout=600) as resp:
        word = re.sub(r"[^A-Z]", "", json.loads(resp.read().decode("utf-8"))["message"]["content"].upper())
    if word.startswith("PASS"):
        return True
    if word.startswith("FAIL"):
        return False
    return None


def claude_vote(model, criterion, output, cost):
    """One vote from a Claude model through `claude -p` (PAID: ~0.28 USD per vote on 2026-12-19, the claude -p overhead, not the judge):
    the same one-word prompt, no tools, a one-line system prompt."""
    prompt = HARNESS_PROMPT.format(criterion=criterion, n=len(output), output=output)
    res = subprocess.run(
        ["claude", "-p", "--model", model, "--output-format", "json", "--tools", "",
         "--system-prompt", "You are a strict grader.", "--no-session-persistence"],
        input=prompt, capture_output=True, text=True, timeout=300)
    try:
        out = json.loads(res.stdout)
    except ValueError:
        return None
    cost[0] += out.get("total_cost_usd") or 0.0
    word = re.sub(r"[^A-Z]", "", (out.get("result") or "").upper())
    return True if word.startswith("PASS") else False if word.startswith("FAIL") else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--evals", default=str(Path(__file__).resolve().parent.parent / "evals"))
    ap.add_argument("--case", action="append", help="probed case, e.g. form-validation (repeatable)")
    ap.add_argument("--kind", action="append", choices=["gold", "defect", "trivial"])
    ap.add_argument("--model", default="qwen3.8:27b")
    ap.add_argument("--votes", type=int, default=3)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--explain", action="store_true", help="ask which criteria are met, with a reason")
    ap.add_argument("--ollama-url", default=None)
    ap.add_argument("--claude", metavar="MODEL",
                    help="PAID: vote with this Claude model via `claude -p` (e.g. haiku, the harness judge)")
    args = ap.parse_args()

    url = ollama_base_url(args.ollama_url)
    evals = Path(args.evals)
    wrong = 0
    cost = [0.0]
    who = f"claude:{args.claude}" if args.claude else f"ollama:{args.model}"
    print(f"model {who}, {args.votes} votes, mode {'explain' if args.explain and not args.claude else 'harness'}")
    for d in sorted(evals.glob("probe-*-*")):
        m = re.fullmatch(r"probe-(.+)-(gold|defect|trivial)", d.name)
        if not m or (args.case and m.group(1) not in args.case) or (args.kind and m.group(2) not in args.kind):
            continue
        case, kind = m.groups()
        answer = probe_answer((d / "prompt.md").read_text(encoding="utf-8"))
        crit = d / "graders" / "criteria.md"
        if answer is None or not crit.exists():
            print(f"{d.name}: no answer between the markers or no graders/criteria.md", file=sys.stderr)
            wrong += 1
            continue
        rubric = body_without_frontmatter(crit.read_text(encoding="utf-8")).strip()
        votes, reasons = [], []
        for i in range(args.votes):
            if args.claude:
                v = claude_vote(args.claude, rubric, answer, cost)
            elif args.explain:
                v, why = ollama_judge(url, args.model, rubric, answer, seed=i + 1, temperature=args.temperature)
                reasons.append(why)
            else:
                v = harness_vote(url, args.model, rubric, answer, seed=i + 1, temperature=args.temperature)
            votes.append(v)
        valid = [v for v in votes if v is not None]
        passed = bool(valid) and sum(valid) * 2 > len(valid)
        ok = passed == (kind == "gold")
        wrong += not ok
        shown = " ".join("PASS" if v else "FAIL" if v is False else "?" for v in votes)
        print(f"{'ok   ' if ok else 'WRONG'} {d.name:38} {shown}")
        for r in reasons:
            if r:
                print(f"        - {r}")
    if args.claude:
        print(f"cost of the claude votes: {cost[0]:.4f} USD")
    print("all probes went the expected way" if not wrong else f"{wrong} probe(s) went the wrong way")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
