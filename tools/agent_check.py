#!/usr/bin/env python3
"""Cross-agent check: does a non-Claude model, run as a plain Agent Skills client, apply the rules?

Free, local and vendor-neutral: every call goes to Ollama. For each eval case the script plays a
generic skills client the way the open Agent Skills standard describes it (agentskills.io):

1. Route: the agent model sees only the name and description of the nine skills plus the task and
   names the skills it would load. Checked against `evals/scorecard.json` (`fire` cases must pick
   their skill, `silent` cases must pick none).
2. Answer: the agent model answers the task twice, once with `AGENTS.md` and the SKILL.md bodies of
   the skills it picked (the entry skill `ui-ux` is always added when it picked any), once with no
   skills (baseline).
3. Judge: a judge model, ideally from another model family, grades both answers with the case's
   rubric (`graders/criteria.md`), using the same JSON judge as `scorecard.py --second-judge`.

    python3 tools/agent_check.py                                   # all fire/silent cases
    python3 tools/agent_check.py --case action-buttons --case view-zoom
    python3 tools/agent_check.py --model gemma4:26b-mlx --judge qwen3.8:27b --votes 3
    python3 tools/agent_check.py --route-only                      # only step 1, fast

Result: a table per case and a summary (routing accuracy, pass rate with and without skills,
lift), plus a JSON file under `evals/results/agent-check/` (git-ignored). This does not replace
`claude plugin eval`: there is no tool use, the agent only reads what step 1 chose. It answers the
narrower question whether the skill text itself works for another model family.
"""
import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scorecard import _opener, ollama_base_url, ollama_judge  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def split_front_matter(text):
    """(fields, body) of a Markdown file with simple YAML front matter (folded lines joined)."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    fields, key = {}, None
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z][\w-]*):\s?(.*)$", line)
        if m:
            key = m.group(1)
            fields[key] = m.group(2).strip()
        elif key and line.startswith((" ", "\t")):
            fields[key] += " " + line.strip()
    return fields, text[end + 4:].lstrip("\n")


def load_skills(skills_dir):
    skills = {}
    for md in sorted(skills_dir.glob("*/SKILL.md")):
        fields, body = split_front_matter(md.read_text(encoding="utf-8"))
        skills[fields.get("name", md.parent.name)] = {"description": fields.get("description", ""), "body": body}
    return skills


def agents_md_usage(path):
    """The 'Using the suite' section of AGENTS.md: what any agent is told before the skills."""
    text = path.read_text(encoding="utf-8")
    m = re.search(r"^## Using the suite\n(.*?)(?=^## )", text, re.S | re.M)
    return (m.group(1) if m else text).strip()


def chat(url, model, messages, fmt=None, think=False, seed=1, temperature=0.0, num_ctx=32768, timeout=900):
    body = {"model": model, "stream": False, "think": think, "messages": messages,
            "options": {"temperature": temperature, "seed": seed, "num_ctx": num_ctx}}
    if fmt:
        body["format"] = fmt
    req = urllib.request.Request(url.rstrip("/") + "/api/chat", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with _opener(url).open(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))["message"]["content"]


ROUTE_SYSTEM = (
    "You are a coding agent. These skills are installed; each has a name and a description of when "
    "to use it. Before you work on a task you decide which skills to load. Load a skill only when "
    "its description fits the task; load none when no description fits."
)


def route(url, model, skills, task, think):
    catalog = "\n".join(f"- {n}: {s['description']}" for n, s in skills.items())
    fmt = {"type": "object",
           "properties": {"skills": {"type": "array", "items": {"type": "string", "enum": list(skills)}}},
           "required": ["skills"]}
    out = chat(url, model, [
        {"role": "system", "content": ROUTE_SYSTEM},
        {"role": "user", "content": f"Installed skills:\n{catalog}\n\nTask:\n<<<\n{task}\n>>>\n\n"
                                    "Return {\"skills\": [names of the skills to load]}."},
    ], fmt=fmt, think=think)
    try:
        return [s for s in json.loads(out).get("skills", []) if s in skills]
    except (ValueError, AttributeError):
        return None


def answer(url, model, task, think, usage=None, loaded=None, skills=None, timeout=900):
    system = "You are a coding agent helping a software team. Answer the task directly and completely."
    if loaded:
        parts = [system,
                 "Instructions for this project (AGENTS.md):\n" + usage,
                 # Without this note the model announces that it will read the files first and stops:
                 # this check has no file tools, so the skills it picked are already here.
                 "The skills you chose are already loaded below; you have no file tools and cannot open "
                 "other files. Apply the skills and answer the task now, in full."]
        for name in loaded:
            parts.append(f"=== Skill {name} (SKILL.md) ===\n{skills[name]['body']}")
        system = "\n\n".join(parts)
    return chat(url, model, [{"role": "system", "content": system}, {"role": "user", "content": task}],
                think=think, temperature=0.2, timeout=timeout)


def judge(url, model, rubric, text, votes):
    """(verdict, reasons): majority of the votes, None when no vote was usable."""
    vs, reasons = [], []
    for i in range(votes):
        try:
            v, why = ollama_judge(url, model, rubric, text, seed=i + 1, temperature=0.0 if votes == 1 else 0.7)
        except OSError as e:  # timeout or connection error: no vote
            v, why = None, f"judge error: {e}"
        vs.append(v)
        reasons.append(why)
    valid = [v for v in vs if v is not None]
    return ((sum(valid) * 2 > len(valid)) if valid else None), reasons


def safe_answer(*a, **kw):
    try:
        return answer(*a, **kw)
    except OSError as e:  # timeout or connection error: the case gets no verdict
        print(f"        agent error: {e}", file=sys.stderr)
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--case", action="append", help="eval case, e.g. action-buttons (repeatable)")
    ap.add_argument("--model", default="qwen3.8:27b", help="agent model under test (Ollama)")
    ap.add_argument("--judge", default="gemma4:26b-mlx", help="judge model, ideally another family")
    ap.add_argument("--votes", type=int, default=1, help="judge votes per answer (majority)")
    ap.add_argument("--think", action="store_true", help="let the agent model think (slower)")
    ap.add_argument("--route-only", action="store_true", help="only check which skills are picked")
    ap.add_argument("--no-baseline", action="store_true", help="skip the answer without skills")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per agent answer")
    ap.add_argument("--ollama-url", default=None)
    args = ap.parse_args()

    url = ollama_base_url(args.ollama_url)
    skills = load_skills(ROOT / "skills")
    usage = agents_md_usage(ROOT / "AGENTS.md")
    cases = json.loads((ROOT / "evals" / "scorecard.json").read_text(encoding="utf-8"))["cases"]
    chosen = {k: v for k, v in cases.items() if v.get("expect") in ("fire", "silent")
              and (not args.case or k in args.case)}
    if not chosen:
        print("no matching fire/silent case", file=sys.stderr)
        return 2

    print(f"agent {args.model}, judge {args.judge}, {args.votes} vote(s), {len(chosen)} case(s), {url}")
    rows, start = [], time.time()
    for name, meta in sorted(chosen.items()):
        case_dir = ROOT / "evals" / name
        _, task = split_front_matter((case_dir / "prompt.md").read_text(encoding="utf-8"))
        try:
            picked = route(url, args.model, skills, task.strip(), args.think)
        except OSError as e:
            print(f"        route error: {e}", file=sys.stderr)
            picked = None
        want = meta.get("skill")
        if picked is None:
            route_ok = None
        elif meta["expect"] == "silent":
            route_ok = not picked
        else:
            route_ok = want in picked
        row = {"case": name, "expect": meta["expect"], "want": want, "picked": picked, "route_ok": route_ok}
        crit = case_dir / "graders" / "criteria.md"
        if not args.route_only and meta["expect"] == "fire" and crit.exists():
            rubric = split_front_matter(crit.read_text(encoding="utf-8"))[1].strip()
            loaded = list(dict.fromkeys((["ui-ux"] if picked else []) + (picked or [])))
            if loaded:
                with_text = safe_answer(url, args.model, task, args.think, usage, loaded, skills,
                                        timeout=args.timeout)
                row["with"], row["with_reasons"] = (judge(url, args.judge, rubric, with_text, args.votes)
                                                    if with_text else (None, []))
                row["with_answer"] = with_text
            else:  # a fire case where no skill was picked counts as a failure with skills
                row["with"] = False
            if not args.no_baseline:
                base_text = safe_answer(url, args.model, task, args.think, timeout=args.timeout)
                row["without"], row["without_reasons"] = (judge(url, args.judge, rubric, base_text, args.votes)
                                                          if base_text else (None, []))
                row["without_answer"] = base_text
        rows.append(row)
        mark = {True: "ok   ", False: "WRONG", None: "?    "}[route_ok]
        res = ""
        if "with" in row:
            fmt = {True: "PASS", False: "FAIL", None: "?"}
            res = f"  with {fmt[row['with']]}" + (f" / without {fmt[row['without']]}" if "without" in row else "")
        print(f"{mark} {name:28} picked {','.join(picked or []) or '-':30}{res}", flush=True)

    routed = [r for r in rows if r["route_ok"] is not None]
    summary = {"agent": args.model, "judge": args.judge, "votes": args.votes, "cases": len(rows),
               "seconds": round(time.time() - start),
               "routing_accuracy": round(sum(r["route_ok"] for r in routed) / len(routed), 3) if routed else None}
    graded = [r for r in rows if r.get("with") is not None]
    if graded:
        summary["pass_with"] = round(sum(r["with"] for r in graded) / len(graded), 3)
    both = [r for r in rows if r.get("with") is not None and r.get("without") is not None]
    # answers and judge reasons are saved in the JSON file so a FAIL can be read, not guessed
    if both:
        summary["pass_without"] = round(sum(r["without"] for r in both) / len(both), 3)
        summary["lift_pp"] = round(100 * (sum(r["with"] for r in both) - sum(r["without"] for r in both)) / len(both), 1)
    print(json.dumps(summary, indent=2))

    out_dir = ROOT / "evals" / "results" / "agent-check"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{re.sub(r'[^A-Za-z0-9._-]', '_', args.model)}-{time.strftime('%Y%m%d-%H%M%S')}.json"
    out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=2), encoding="utf-8")
    print(f"saved {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
