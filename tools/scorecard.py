#!/usr/bin/env python3
"""Scorecard for the UI/UX Behaves skills.

Turns the output of `claude plugin eval` (aggregate-result.json) into the metrics defined in
evals/README.md: functionality (pass rate, skill lift, normalized gain), triggering (recall,
false trigger rate, precision), breadth (behave-key, sub-skill and context coverage), depth
(rubric points, edge-case share, grader agreement), judge checks (probes with a gold, a defective
and a trivial answer; judge vote splits), application (usability sessions) and cost.

This is a maintainer tool. The plugin itself does not load or run it. Python 3.9+, standard
library only.

Examples:
  python3 tools/scorecard.py evals/results/<run>/aggregate-result.json
  python3 tools/scorecard.py run-positive.json run-negative.json --out evals/scorecard-report.md
  python3 tools/scorecard.py run.json --export-labels labels.csv      # sheet for a second grader
  python3 tools/scorecard.py run.json --labels labels.csv --usability sessions.csv --gate
  python3 tools/scorecard.py run.json --export-labels labels.csv --second-judge qwen3:32b
      # a local Ollama model (another model family) fills `second_pass` as the second grader
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------- small statistics helpers

def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def wilson(k, n, z=1.96):
    """95 % Wilson interval for k successes in n trials."""
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def diff_ci(p1, n1, p0, n0, z=1.96):
    """95 % normal-approximation interval for p1 - p0 (runs pooled)."""
    if not n1 or not n0:
        return (None, None)
    se = math.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    d = p1 - p0
    return (d - z * se, d + z * se)


def normalized_gain(p_with, p_without):
    """Hake's g = (with - without) / (1 - without). Undefined when the baseline is already 1."""
    if p_with is None or p_without is None or p_without >= 1:
        return None
    return (p_with - p_without) / (1 - p_without)


def cohen_kappa(a, b):
    """Cohen's kappa for two lists of booleans of equal length."""
    n = len(a)
    if n == 0:
        return None, None
    agree = sum(1 for x, y in zip(a, b) if x == y) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    if pe >= 1:
        return (1.0 if agree == 1 else None), agree
    return (agree - pe) / (1 - pe), agree


def gwet_ac1(a, b):
    """Gwet's AC1 for two raters and two categories (Gwet 2008).

    Unlike kappa it does not collapse when nearly every verdict is a pass (the "kappa paradox",
    Feinstein & Cicchetti 1990): chance agreement is 2q(1 - q) with q the mean pass share of both
    raters, which is small exactly when kappa's chance term is large.
    """
    n = len(a)
    if n == 0:
        return None
    agree = sum(1 for x, y in zip(a, b) if x == y) / n
    q = (sum(a) + sum(b)) / (2 * n)
    pe = 2 * q * (1 - q)
    if pe >= 1:
        return None
    return (agree - pe) / (1 - pe)


def fmt(x, pct=False, digits=2):
    if x is None:
        return "n/a"
    if pct:
        return f"{x * 100:.0f} %"
    return f"{x:.{digits}f}"


def fmt_pp(x):
    return "n/a" if x is None else f"{x * 100:+.1f} pp"


def fmt_ci(lo, hi, pp=False):
    if lo is None:
        return ""
    if pp:
        return f" [{lo * 100:+.1f}, {hi * 100:+.1f}]"
    return f" [{lo * 100:.0f}, {hi * 100:.0f} %]"


# ---------------------------------------------------------------- inputs

def load_config(path: Path):
    cfg = json.loads(path.read_text(encoding="utf-8"))
    cfg.setdefault("trigger_grader", "skill")
    return cfg


def load_catalog(path: Path):
    """Behave keys and their sub-skill from the table between the behave-keys markers."""
    text = path.read_text(encoding="utf-8")
    m = re.search(r"<!-- behave-keys:start -->(.*?)<!-- behave-keys:end -->", text, re.S)
    body = m.group(1) if m else text
    keys = {}
    for line in body.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[0].startswith("`"):
            keys[cells[0].strip("`")] = cells[4]
    return keys


def case_dirs(evals_dir: Path):
    return sorted(p.parent.name for p in evals_dir.glob("*/prompt.md"))


def rubric_points(evals_dir: Path, case: str):
    """Numbered criteria across the case's llm graders."""
    n = 0
    for g in (evals_dir / case / "graders").glob("*.md"):
        text = g.read_text(encoding="utf-8")
        if re.search(r"^type:\s*llm\s*$", text, re.M):
            n += len(re.findall(r"^\s*\d+\.\s", text, re.M))
    return n


def load_results(paths):
    """Merge cases from one or more aggregate-result.json files (later files win per case)."""
    cases, meta = {}, []
    for p in paths:
        data = json.loads(Path(p).read_text(encoding="utf-8"))
        meta.append({
            "file": str(p),
            "claudeVersion": data.get("claudeVersion"),
            "model": data.get("model") or (data.get("suite") or {}).get("model"),
            "judgeModel": data.get("judgeModel") or (data.get("suite") or {}).get("judgeModel"),
            "startedAt": data.get("startedAt"),
            "ablation": (data.get("suite") or {}).get("ablation"),
            "partial": data.get("partial"),
            "partialReason": data.get("partialReason"),
            "costUsd": data.get("costUsd"),
        })
        for c in data.get("cases", []):
            old = cases.get(c["name"])
            arms = c.get("arms") or {}
            if old and not any(n != "with" and runs for n, runs in arms.items()):
                # A with-only re-run (--ablation none) keeps the earlier baseline arm, so a round
                # that changed only skill files does not pay for the runs without the plugin again.
                base = {n: r for n, r in (old.get("arms") or {}).items() if n != "with"}
                if base:
                    c = {**c, "arms": {**arms, **base}}
            cases[c["name"]] = c
    return cases, meta


def split_arms(case):
    arms = case.get("arms") or {}
    with_runs = arms.get("with", [])
    base_runs = []
    for name, runs in arms.items():
        if name != "with":  # the no-plugin baseline arm, whatever the CLI calls it
            base_runs = runs
            break
    return with_runs, base_runs


def judge_threw(g):
    """An LLM grader whose judge call failed ("grader threw: Request was aborted."): no verdict."""
    return (g.get("explanation") or "").startswith("grader threw")


def ok_runs(runs):
    """Runs that reached the agent and got a verdict. Harness failures (auth, setup) and runs whose
    scored judge call failed are not scored; their `passed: false` says nothing about the answer."""
    good = [r for r in runs if not r.get("error")
            and not any(judge_threw(g) and g.get("scored", True) for g in r.get("graders", []))]
    return good, len(runs) - len(good)


def grader(run, name):
    for g in run.get("graders", []):
        if g.get("name") == name:
            return g
    return None


def llm_grader_names(case):
    return [g["name"] for g in case.get("graders", []) if g.get("type") == "llm"]


# ---------------------------------------------------------------- metrics

def functionality(cfg, results):
    rows, k1, n1, k0, n0, harness_failures = [], 0, 0, 0, 0, 0
    for name, meta in cfg["cases"].items():
        if meta.get("expect") != "fire" or name not in results:
            continue
        w, b = split_arms(results[name])
        w, fw = ok_runs(w)
        b, fb = ok_runs(b)
        harness_failures += fw + fb
        pw = mean(1.0 if r.get("passed") else 0.0 for r in w)
        pb = mean(1.0 if r.get("passed") else 0.0 for r in b)
        rows.append({
            "case": name,
            "runs_with": len(w), "runs_without": len(b),
            "pass_with": pw, "pass_without": pb,
            "lift": (pw - pb) if pw is not None and pb is not None else None,
            "gain": normalized_gain(pw, pb),
        })
        if w:
            k1 += sum(1 for r in w if r.get("passed")); n1 += len(w)
        if b:
            k0 += sum(1 for r in b if r.get("passed")); n0 += len(b)
    p1 = k1 / n1 if n1 else None
    p0 = k0 / n0 if n0 else None
    lifts = [r["lift"] for r in rows if r["lift"] is not None]
    suite = {
        "pass_with": p1, "pass_with_ci": wilson(k1, n1),
        "pass_without": p0,
        "lift": mean(lifts),
        "lift_ci": diff_ci(p1, n1, p0, n0) if p1 is not None and p0 is not None else (None, None),
        "gain": normalized_gain(p1, p0),
        "negative_lift_cases": [r["case"] for r in rows if r["lift"] is not None and r["lift"] < 0],
        "harness_failures": harness_failures,
    }
    return rows, suite


def triggering(cfg, results):
    tg = cfg["trigger_grader"]
    tp = fn = fp = tn = 0
    per_case = []
    for name, meta in cfg["cases"].items():
        if name not in results or meta.get("expect") not in ("fire", "silent"):
            continue
        w, _ = split_arms(results[name])
        w, _ = ok_runs(w)
        fired = 0
        seen = 0
        for r in w:
            g = grader(r, tg)
            if g is None:
                continue
            seen += 1
            # positive cases: the grader passes when the expected sub-skill fired;
            # negative cases: the grader passes when no ui-ux skill fired (min 0, max 0).
            did_fire = bool(g.get("passed")) if meta.get("expect") == "fire" else not g.get("passed")
            fired += did_fire
        if not seen:
            continue
        per_case.append({"case": name, "expect": meta.get("expect"), "fired": fired, "runs": seen})
        if meta.get("expect") == "fire":
            tp += fired; fn += seen - fired
        else:
            fp += fired; tn += seen - fired
    recall = tp / (tp + fn) if tp + fn else None
    ftr = fp / (fp + tn) if fp + tn else None
    precision = tp / (tp + fp) if tp + fp else None
    return per_case, {"recall": recall, "recall_ci": wilson(tp, tp + fn),
                      "false_trigger_rate": ftr, "ftr_ci": wilson(fp, fp + tn),
                      "precision": precision, "tp": tp, "fn": fn, "fp": fp, "tn": tn}


def breadth(cfg, catalog):
    fire = {n: m for n, m in cfg["cases"].items() if m.get("expect") == "fire"}
    covered = {k for m in fire.values() for k in m.get("keys", [])}
    unknown = sorted(k for k in covered if k not in catalog)
    covered &= set(catalog)
    by_skill = {}
    for key, skill in catalog.items():
        s = by_skill.setdefault(skill, {"keys": 0, "covered": 0, "cases": 0})
        s["keys"] += 1
        s["covered"] += key in covered
    for m in fire.values():
        if m.get("skill") in by_skill:
            by_skill[m["skill"]]["cases"] += 1
    contexts = set(cfg.get("contexts", []))
    seen_ctx = {c for m in fire.values() for c in m.get("contexts", [])}
    return {
        "keys_total": len(catalog),
        "keys_covered": len(covered),
        "key_coverage": len(covered) / len(catalog) if catalog else None,
        "skill_coverage": (sum(1 for s in by_skill.values() if s["cases"]) / len(by_skill)) if by_skill else None,
        "by_skill": by_skill,
        "context_coverage": len(seen_ctx & contexts) / len(contexts) if contexts else None,
        "contexts_missing": sorted(contexts - seen_ctx),
        "unknown_keys": unknown,
    }


def depth(cfg, evals_dir):
    fire = {n: m for n, m in cfg["cases"].items() if m.get("expect") == "fire"}
    points = {n: rubric_points(evals_dir, n) for n in fire if (evals_dir / n).is_dir()}
    edge = sum(1 for m in fire.values() if m.get("kind") == "edge")
    return {
        "rubric_points": points,
        "rubric_points_mean": mean(points.values()),
        "rubric_points_min": min(points.values()) if points else None,
        "edge_share": edge / len(fire) if fire else None,
    }


def fired_not_applied(cfg, results):
    """Positive cases, with arm: runs where the expected skill fired but the answer still failed.

    "Demystifying Agent Skills" (2026) finds a skill-specific failure: the skill loads but is
    ignored or misapplied. Lift alone hides it, because those runs look like baseline failures.
    """
    tg = cfg["trigger_grader"]
    fired = failed_fired = unfired_passed = unfired = 0
    per_case = []
    for name, meta in cfg["cases"].items():
        if meta.get("expect") != "fire" or name not in results:
            continue
        w, _ = ok_runs(split_arms(results[name])[0])
        f = ff = 0
        for r in w:
            g = grader(r, tg)
            if g is None:
                continue
            if g.get("passed"):
                f += 1
                ff += not r.get("passed")
            else:
                unfired += 1
                unfired_passed += bool(r.get("passed"))
        fired += f
        failed_fired += ff
        if ff:
            per_case.append({"case": name, "fired": f, "fired_but_failed": ff})
    return {
        "fired": fired, "fired_but_failed": failed_fired,
        "rate": failed_fired / fired if fired else None,
        "rate_ci": wilson(failed_fired, fired),
        "not_fired": unfired, "not_fired_but_passed": unfired_passed,
        "cases": per_case,
    }


def probe_checks(cfg, results):
    """Judge validity from probe cases: the agent repeats a fixed answer, the case's rubric grades it.

    gold    must pass (the rubric can be met),
    defect  must fail (one rule broken: the judge notices a change that matters),
    trivial must fail (a generic answer without the rules does not pass).
    """
    kinds = {"gold": [0, 0], "defect": [0, 0], "trivial": [0, 0]}
    rows = []
    for name, meta in cfg["cases"].items():
        if meta.get("expect") != "probe" or name not in results:
            continue
        runs, _ = ok_runs(split_arms(results[name])[0])
        k = sum(1 for r in runs if r.get("passed"))
        kind = meta.get("probe")
        if kind in kinds:
            kinds[kind][0] += k
            kinds[kind][1] += len(runs)
        expected_pass = kind == "gold"
        wrong = (len(runs) - k) if expected_pass else k
        rows.append({"case": name, "of": meta.get("probe_of"), "probe": kind,
                     "passed": k, "runs": len(runs), "wrong": wrong})
    g, d, t = kinds["gold"], kinds["defect"], kinds["trivial"]
    bad_k, bad_n = d[1] - d[0] + t[1] - t[0], d[1] + t[1]
    return {
        "gold_pass": g[0] / g[1] if g[1] else None, "gold_pass_ci": wilson(*g),
        "defect_caught": (d[1] - d[0]) / d[1] if d[1] else None,
        "trivial_caught": (t[1] - t[0]) / t[1] if t[1] else None,
        "sensitivity": bad_k / bad_n if bad_n else None, "sensitivity_ci": wilson(bad_k, bad_n),
        "cases": rows,
    }


def _vote(v):
    """One judge vote as True/False, whatever shape the CLI uses."""
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v >= 0.5
    if isinstance(v, str):
        u = v.strip().upper()
        return True if u.startswith("PASS") else False if u.startswith("FAIL") else None
    if isinstance(v, dict):
        for k in ("passed", "pass", "verdict", "vote", "score"):
            if k in v:
                return _vote(v[k])
    return None


def judge_votes(cfg, results):
    """Share of LLM-grader verdicts whose independent judge votes disagree.

    `claude plugin eval` samples the judge several times and takes the majority. A split vote
    means the verdict would have flipped with a different sample (13.6 % of pairwise verdicts in
    "The Coin Flip Judge?", 2026). Measured only where the result file carries the votes.
    """
    split = total = 0
    per_case = {}
    for name, meta in cfg["cases"].items():
        if name not in results or meta.get("expect") not in ("fire", "probe"):
            continue
        names = llm_grader_names(results[name])
        w, b = split_arms(results[name])
        for r in ok_runs(w)[0] + ok_runs(b)[0]:
            for gname in names:
                g = grader(r, gname) or {}
                raw = g.get("judge_votes", g.get("judgeVotes", g.get("votes")))
                if not isinstance(raw, list) or len(raw) < 2:
                    continue
                votes = [x for x in (_vote(v) for v in raw) if x is not None]
                if len(votes) < 2:
                    continue
                total += 1
                if len(set(votes)) > 1:
                    split += 1
                    per_case[name] = per_case.get(name, 0) + 1
    return {"verdicts": total, "split": split, "rate": split / total if total else None,
            "cases": sorted(per_case.items(), key=lambda x: -x[1])}


SAME_FAMILY = re.compile(r"claude|haiku|sonnet|opus|fable|anthropic", re.I)


def _text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type", "text") == "text")
    return ""


def answer_text(run, gname=None):
    """The agent's final answer: the `evidence` the CLI showed its judge (the last message), else
    other fields of the result file, else the trace."""
    for g in run.get("graders", []):
        if (gname is None or g.get("name") == gname) and isinstance(g.get("evidence"), str) and g["evidence"].strip():
            return g["evidence"]
    for k in ("output", "finalOutput", "final_output", "result", "response", "finalText", "text"):
        v = run.get(k)
        if isinstance(v, str) and v.strip():
            return v
    path = run.get("tracePath") or run.get("trace_path")
    if not path or not Path(path).is_file():
        return ""
    last = ""
    raw = Path(path).read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    try:
        items = json.loads(raw)
        if isinstance(items, list):
            lines = [json.dumps(x) for x in items]
        elif isinstance(items, dict) and isinstance(items.get("messages"), list):
            lines = [json.dumps(x) for x in items["messages"]]
    except ValueError:
        pass
    for line in lines:
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        if ev.get("type") == "result" and isinstance(ev.get("result"), str):
            last = ev["result"]
            continue
        msg = ev.get("message") if isinstance(ev.get("message"), dict) else ev
        if msg.get("role") == "assistant" or ev.get("type") == "assistant":
            t = _text_of(msg.get("content"))
            if t.strip():
                last = t
    return last


def result_rubrics(results):
    """{(case, grader): rubric} as the judge saw it in that run (rubrics may have changed since)."""
    out = {}
    for name, c in results.items():
        for g in c.get("graders", []):
            text = g.get("graderMarkdown") or (g.get("config") or {}).get("criteria")
            if g.get("type") == "llm" and text:
                out[(name, g.get("name"))] = text.strip()
    return out


def rubric_text(evals_dir: Path, case: str, gname: str):
    p = evals_dir / case / "graders" / f"{gname}.md"
    if not p.is_file():
        return ""
    text = p.read_text(encoding="utf-8")
    return text.split("---", 2)[-1].strip() if text.startswith("---") else text.strip()


def export_labels(cfg, results, path):
    """Sheet for a second, independent grader (a person or another judge model)."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case", "run", "grader", "judge_pass", "judge_explanation", "trace", "second_pass",
                    "second_grader", "answer", "arm"])
        for name, meta in cfg["cases"].items():
            if meta.get("expect") not in ("fire", "probe") or name not in results:
                continue
            names = llm_grader_names(results[name])
            with_runs, base_runs = split_arms(results[name])
            # Both arms and the probes: the with arm alone passes ~90 %, and at that prevalence
            # kappa says little (kappa paradox). Baseline answers and defect probes add real fails.
            for arm, arm_runs in (("with", with_runs), ("without", base_runs)):
                runs, _ = ok_runs(arm_runs)
                for i, r in enumerate(runs):
                    for gname in names:
                        g = grader(r, gname)
                        if g is None or judge_threw(g):
                            continue
                        w.writerow([name, i, gname, int(bool(g.get("passed"))),
                                    (g.get("explanation") or "").replace("\n", " "),
                                    r.get("tracePath", ""), "", "", answer_text(r, gname), arm])


LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]"}


def ollama_base_url(value=None):
    """Base URL of the Ollama server, read the way Ollama reads OLLAMA_HOST.

    Accepts `host`, `host:port`, `:port` or a full URL; adds `http://` and the default port 11434
    when they are missing, and maps 0.0.0.0 (a listen address) to 127.0.0.1.
    """
    raw = (value or os.environ.get("OLLAMA_HOST") or "").strip() or "http://127.0.0.1:11434"
    if "://" not in raw:
        raw = "http://" + raw
    parts = urllib.parse.urlsplit(raw)
    host = parts.hostname or "127.0.0.1"
    if host in ("0.0.0.0", "::"):
        host = "127.0.0.1"
    port = parts.port or 11434
    host_part = f"[{host}]" if ":" in host else host
    return f"{parts.scheme or 'http'}://{host_part}:{port}{parts.path.rstrip('/')}"


def _opener(url):
    """A local Ollama is reached directly: proxy variables (HTTP(S)_PROXY, a corporate proxy with its
    own certificate) must not reroute requests to localhost."""
    host = urllib.parse.urlsplit(url).hostname or ""
    if host in LOCAL_HOSTS or host.startswith("127."):
        return urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return urllib.request.build_opener()


JUDGE_SYSTEM = (
    "You grade one answer against a rubric. Read the rubric and the answer, check each numbered "
    "criterion on its own, and follow the rubric's own pass rule. Judge what the answer says, not "
    "how long or confident it is. Reply only with the JSON object asked for."
)


def ollama_judge(url, model, rubric, answer, seed=None, temperature=0.0, timeout=600):
    """One verdict from a local Ollama model: True (pass), False (fail) or None (no usable reply)."""
    body = {
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": JUDGE_SYSTEM},
            {"role": "user", "content": f"Rubric:\n{rubric}\n\nAnswer to grade:\n<<<\n{answer}\n>>>\n\n"
                                        "Return {\"criteria_met\": [numbers of the criteria clearly met], "
                                        "\"pass\": true or false, \"reason\": one sentence}."},
        ],
        "format": {"type": "object",
                   "properties": {"criteria_met": {"type": "array", "items": {"type": "integer"}},
                                  "pass": {"type": "boolean"}, "reason": {"type": "string"}},
                   "required": ["criteria_met", "pass", "reason"]},
        "options": {"temperature": temperature, **({"seed": seed} if seed is not None else {})},
    }
    req = urllib.request.Request(url.rstrip("/") + "/api/chat", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with _opener(url).open(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    try:
        out = json.loads(data["message"]["content"])
        return bool(out["pass"]), out.get("reason", "")
    except (KeyError, ValueError, TypeError):
        return None, ""


def second_judge(path, evals_dir, model, url, votes=3, rubrics=None):
    """Fill `second_pass` in a label sheet with a local Ollama model (majority of `votes` samples)."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys()) if rows else []
    for extra in ("second_votes", "second_reason"):
        if extra not in fields:
            fields.append(extra)
    done = skipped = split = 0
    for row in rows:
        if (row.get("second_pass") or "").strip() in ("0", "1"):
            continue  # a person already graded it: keep that
        answer = (row.get("answer") or "").strip()
        rubric = (rubrics or {}).get((row["case"], row["grader"])) or rubric_text(evals_dir, row["case"], row["grader"])
        if not answer or not rubric:
            skipped += 1
            continue
        vs, reason = [], ""
        for i in range(votes):
            v, why = ollama_judge(url, model, rubric, answer, seed=i + 1,
                                  temperature=0.0 if votes == 1 else 0.7)
            if v is not None:
                vs.append(v)
                reason = reason or why
        if not vs:
            skipped += 1
            continue
        verdict = sum(vs) * 2 > len(vs)
        split += len(set(vs)) > 1
        row["second_pass"] = "1" if verdict else "0"
        row["second_grader"] = f"ollama:{model}"
        row["second_votes"] = "".join("P" if v else "F" for v in vs)
        row["second_reason"] = reason.replace("\n", " ")
        done += 1
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return done, skipped, split


def agreement(path):
    a, b, who = [], [], set()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s = (row.get("second_pass") or "").strip()
            if s in ("0", "1"):
                a.append(row["judge_pass"].strip() == "1")
                b.append(s == "1")
                who.add((row.get("second_grader") or "").strip() or "unnamed")
    kappa, raw = cohen_kappa(a, b)
    table = {"both_pass": sum(1 for x, y in zip(a, b) if x and y),
             "both_fail": sum(1 for x, y in zip(a, b) if not x and not y),
             "judge_only_pass": sum(1 for x, y in zip(a, b) if x and not y),
             "second_only_pass": sum(1 for x, y in zip(a, b) if y and not x)}
    return {"n": len(a), "kappa": kappa, "ac1": gwet_ac1(a, b), "raw_agreement": raw, "table": table,
            "judge_pass_share": sum(a) / len(a) if a else None, "second_graders": sorted(who),
            "same_family": sorted(w for w in who if SAME_FAMILY.search(w))}


def usability(path):
    per = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            v = per.setdefault(row["variant"].strip(), {"success": [], "time": [], "errors": [], "sus": []})
            if (row.get("success") or "").strip() != "":
                v["success"].append(float(row["success"]))
                if float(row["success"]) >= 1 and (row.get("time_seconds") or "").strip():
                    v["time"].append(float(row["time_seconds"]))  # time on task: successful attempts only
                if (row.get("errors") or "").strip():
                    v["errors"].append(float(row["errors"]))
            if (row.get("sus") or "").strip():
                v["sus"].append(float(row["sus"]))
    out = {}
    for name, v in per.items():
        k, n = int(sum(v["success"])), len(v["success"])
        out[name] = {
            "attempts": n,
            "task_success": k / n if n else None,
            "task_success_ci": wilson(k, n),
            "time_median": statistics.median(v["time"]) if v["time"] else None,
            "errors_per_attempt": mean(v["errors"]),
            "sus": mean(v["sus"]),
            "sus_n": len(v["sus"]),
        }
    return out


def cost(cfg, results, lift):
    cw, cb, dw, db, tw, tb = [], [], [], [], [], []
    for name, meta in cfg["cases"].items():
        if meta.get("expect") != "fire" or name not in results:
            continue
        w, b = split_arms(results[name])
        w, _ = ok_runs(w); b, _ = ok_runs(b)
        cw += [r.get("costUsd", 0) for r in w]; cb += [r.get("costUsd", 0) for r in b]
        dw += [r.get("durationSeconds", 0) for r in w]; db += [r.get("durationSeconds", 0) for r in b]
        tw += [r.get("turns", 0) for r in w]; tb += [r.get("turns", 0) for r in b]
    d_cost = (mean(cw) - mean(cb)) if cw and cb else None
    per_point = (d_cost / (lift * 100)) if d_cost is not None and lift and lift > 0 else None
    return {
        "cost_with": mean(cw), "cost_without": mean(cb), "cost_delta": d_cost,
        "duration_with": mean(dw), "duration_without": mean(db),
        "turns_with": mean(tw), "turns_without": mean(tb),
        "cost_per_lift_point": per_point,
    }


def static_footprint(root: Path):
    rows = []
    for p in sorted(root.glob("skills/*/SKILL.md")):
        text = p.read_text(encoding="utf-8")
        m = re.search(r"^description:\s*(.*)$", text, re.M)
        body = text.split("---", 2)[-1] if text.startswith("---") else text
        rows.append({
            "skill": p.parent.name,
            "lines": len(body.strip().splitlines()),
            "approx_tokens": len(text.encode("utf-8")) // 4,
            "description_chars": len(m.group(1)) if m else 0,
        })
    return rows


# ---------------------------------------------------------------- report

def check(value, threshold, kind):
    if value is None or threshold is None:
        return "not measured"
    ok = value >= threshold if kind == "min" else value <= threshold
    return "pass" if ok else "FAIL"


def build(args):
    cfg = load_config(Path(args.config))
    evals_dir = Path(args.config).parent
    catalog = load_catalog(ROOT / cfg["catalog"])
    results, meta = load_results(args.results)
    th = cfg.get("thresholds", {})

    func_rows, func = functionality(cfg, results)
    trig_rows, trig = triggering(cfg, results)
    br = breadth(cfg, catalog)
    dp = depth(cfg, evals_dir)
    agr = agreement(args.labels) if args.labels else None
    usa = usability(args.usability) if args.usability else None
    cs = cost(cfg, results, func["lift"])
    fna = fired_not_applied(cfg, results)
    pr = probe_checks(cfg, results)
    jv = judge_votes(cfg, results)
    st = static_footprint(ROOT)

    dirs = set(case_dirs(evals_dir))
    warnings = []
    for d in sorted(dirs - set(cfg["cases"])):
        warnings.append(f"Eval case `{d}` has no entry in scorecard.json, so it counts nowhere.")
    for c in sorted(set(cfg["cases"]) - dirs):
        warnings.append(f"scorecard.json names `{c}`, but evals/{c}/prompt.md does not exist.")
    for name, m in cfg["cases"].items():
        if m.get("expect") == "probe" and m.get("probe_of"):
            src = evals_dir / m["probe_of"] / "graders" / "criteria.md"
            cp = evals_dir / name / "graders" / "criteria.md"
            if src.is_file() and cp.is_file() and src.read_text(encoding="utf-8") != cp.read_text(encoding="utf-8"):
                warnings.append(f"Probe `{name}` grades with an outdated copy of `{m['probe_of']}`'s rubric; "
                                f"copy evals/{m['probe_of']}/graders/criteria.md and check the probe's answer.")
    for k in br["unknown_keys"]:
        warnings.append(f"Key `{k}` is not in the behave catalog.")
    if func["harness_failures"]:
        warnings.append(f"{func['harness_failures']} run(s) failed in the harness (for example sign-in) or got no "
                        "verdict because the judge call failed; they were not scored. Re-run those cases.")
    for m in meta:
        if m.get("partial"):
            warnings.append(f"{m['file']} is partial ({m.get('partialReason')}).")
    for m in meta:
        if m.get("judgeModel") and m.get("model") and m["judgeModel"] == m["model"]:
            warnings.append(f"{m['file']}: the judge model is the model under test ({m['model']}); judges prefer their own answers.")
    judges = sorted({m.get("judgeModel") or "haiku (default)" for m in meta if m.get("startedAt")})
    if len(judges) > 1:
        warnings.append("The result files were graded by different judge models (" + ", ".join(judges) + "); "
                        "their pass rates and lift are not comparable. Re-run the older cases with one judge.")
    if agr and agr["same_family"]:
        warnings.append("The second grader (" + ", ".join(agr["same_family"]) + ") is from the same model family as the judge; "
                        "kappa then measures agreement among Claude models, not validity. Prefer a person or another provider.")
    if results and pr["gold_pass"] is None:
        warnings.append("No probe results: judge sensitivity is not measured (run the `probe` cases).")
    if results and not any(m.get("ablation") == "with-without" for m in meta):
        warnings.append("No result file ran with the baseline arm (--ablation with-without), so lift cannot be measured.")

    neg_lift_case = min((r["lift"] for r in func_rows if r["lift"] is not None), default=None)
    usa_with = (usa or {}).get("with", {})
    max_lines = max((r["lines"] for r in st), default=None)
    checks = [
        ("lift_suite_min", "Skill lift (suite mean)", func["lift"], "min", fmt_pp),
        ("lift_case_min", "Skill lift (worst case)", neg_lift_case, "min", fmt_pp),
        ("pass_with_min", "Pass rate with the plugin", func["pass_with"], "min", lambda x: fmt(x, True)),
        ("trigger_recall_min", "Trigger recall", trig["recall"], "min", lambda x: fmt(x, True)),
        ("false_trigger_rate_max", "False trigger rate", trig["false_trigger_rate"], "max", lambda x: fmt(x, True)),
        ("key_coverage_min", "Behave-key coverage", br["key_coverage"], "min", lambda x: fmt(x, True)),
        ("skill_coverage_min", "Sub-skill coverage", br["skill_coverage"], "min", lambda x: fmt(x, True)),
        ("context_coverage_min", "Context coverage", br["context_coverage"], "min", lambda x: fmt(x, True)),
        ("edge_share_min", "Edge-case share", dp["edge_share"], "min", lambda x: fmt(x, True)),
        ("rubric_points_min", "Rubric points (smallest case)", dp["rubric_points_min"], "min", lambda x: fmt(x, digits=0)),
        ("kappa_min", "Grader agreement (Cohen's kappa)", agr["kappa"] if agr else None, "min", fmt),
        ("ac1_min", "Grader agreement (Gwet's AC1)", agr["ac1"] if agr else None, "min", fmt),
        ("judge_sensitivity_min", "Judge sensitivity (defect and trivial probes fail)", pr["sensitivity"], "min", lambda x: fmt(x, True)),
        ("gold_pass_min", "Gold probes pass", pr["gold_pass"], "min", lambda x: fmt(x, True)),
        ("judge_split_max", "Judge vote splits", jv["rate"], "max", lambda x: fmt(x, True)),
        ("fired_not_applied_max", "Skill fired, answer failed", fna["rate"], "max", lambda x: fmt(x, True)),
        ("cost_per_lift_point_max_usd", "Extra cost per lift point (USD)", cs["cost_per_lift_point"], "max", lambda x: fmt(x, digits=4)),
        ("skill_lines_max", "Longest SKILL.md body (lines)", max_lines, "max", lambda x: fmt(x, digits=0)),
        ("task_success_min", "Usability: task success (with)", usa_with.get("task_success"), "min", lambda x: fmt(x, True)),
        ("sus_min", "Usability: SUS (with)", usa_with.get("sus"), "min", lambda x: fmt(x, digits=1)),
    ]
    gates = set(cfg.get("gates", []))
    verdicts = []
    for key, label, value, kind, f in checks:
        t = th.get(key)
        verdicts.append({
            "key": key, "label": label, "value": value, "shown": f(value) if value is not None else "n/a",
            "threshold": t, "threshold_shown": f(t) if t is not None else "", "kind": kind, "status": check(value, t, kind), "gate": key in gates,
        })

    data = {
        "meta": meta, "functionality": {"suite": func, "cases": func_rows},
        "triggering": {"suite": trig, "cases": trig_rows}, "breadth": br, "depth": dp,
        "agreement": agr, "probes": pr, "judge_votes": jv, "fired_not_applied": fna,
        "usability": usa, "cost": cs, "static": st,
        "checks": verdicts, "warnings": warnings,
    }
    return data


def render(d):
    L = []
    a = L.append
    a("# UI/UX Behaves: skill scorecard\n")
    for m in d["meta"]:
        a(f"- Source: `{m['file']}` (Claude Code {m.get('claudeVersion')}, model {m.get('model') or 'default'}, "
          f"judge {m.get('judgeModel') or 'not in file (CLI default haiku unless --judge-model)'}, {m.get('startedAt')}, ablation {m.get('ablation')})")
    if not d["meta"]:
        a("- Source: no eval results given; only the static parts (breadth, depth, footprint) are measured.")
    a("")
    a("## Summary\n")
    a("| Metric | Value | Threshold | Status | Gate |")
    a("|---|---|---|---|---|")
    for v in d["checks"]:
        t = v["threshold"]
        ts = "" if t is None else (("≥ " if v["kind"] == "min" else "≤ ") + v["threshold_shown"])
        a(f"| {v['label']} | {v['shown']} | {ts} | {v['status']} | {'yes' if v['gate'] else ''} |")
    a("")
    if d["warnings"]:
        a("## Warnings\n")
        for w in d["warnings"]:
            a(f"- {w}")
        a("")

    f = d["functionality"]["suite"]
    a("## 1 Functionality\n")
    a(f"Pass rate with the plugin {fmt(f['pass_with'], True)}{fmt_ci(*f['pass_with_ci'])}, without "
      f"{fmt(f['pass_without'], True)}. Skill lift {fmt_pp(f['lift'])}{fmt_ci(*f['lift_ci'], pp=True)}, "
      f"normalized gain g = {fmt(f['gain'])}. Cases with negative lift: "
      f"{', '.join(f['negative_lift_cases']) or 'none'}.\n")
    if d["functionality"]["cases"]:
        a("| Case | Runs with / without | Pass with | Pass without | Lift | g |")
        a("|---|---|---|---|---|---|")
        for r in d["functionality"]["cases"]:
            a(f"| {r['case']} | {r['runs_with']} / {r['runs_without']} | {fmt(r['pass_with'], True)} | "
              f"{fmt(r['pass_without'], True)} | {fmt_pp(r['lift'])} | {fmt(r['gain'])} |")
        a("")

    n = d["fired_not_applied"]
    a(f"Skill fired but the answer failed: {n['fired_but_failed']} of {n['fired']} runs "
      f"({fmt(n['rate'], True)}{fmt_ci(*n['rate_ci'])}). Skill did not fire but the answer passed: "
      f"{n['not_fired_but_passed']} of {n['not_fired']} runs.")
    if n["cases"]:
        a("Cases: " + ", ".join(f"{c['case']} ({c['fired_but_failed']}/{c['fired']})" for c in n["cases"]) + ".")
    a("")

    t = d["triggering"]["suite"]
    a("## 2 Triggering\n")
    a(f"Recall {fmt(t['recall'], True)}{fmt_ci(*t['recall_ci'])}, false trigger rate "
      f"{fmt(t['false_trigger_rate'], True)}{fmt_ci(*t['ftr_ci'])}, precision {fmt(t['precision'], True)} "
      f"(TP {t['tp']}, FN {t['fn']}, FP {t['fp']}, TN {t['tn']}).\n")
    if d["triggering"]["cases"]:
        a("| Case | Expected | Fired / runs |")
        a("|---|---|---|")
        for r in d["triggering"]["cases"]:
            a(f"| {r['case']} | {r['expect']} | {r['fired']} / {r['runs']} |")
        a("")

    b = d["breadth"]
    a("## 3 Breadth\n")
    a(f"{b['keys_covered']} of {b['keys_total']} behave keys have at least one eval case "
      f"({fmt(b['key_coverage'], True)}). Contexts without a case: {', '.join(b['contexts_missing']) or 'none'}.\n")
    a("| Sub-skill | Keys | Keys with a case | Cases |")
    a("|---|---|---|---|")
    for s, v in sorted(b["by_skill"].items()):
        a(f"| {s} | {v['keys']} | {v['covered']} | {v['cases']} |")
    a("")

    p = d["depth"]
    a("## 4 Depth\n")
    a(f"Rubric points per case: mean {fmt(p['rubric_points_mean'], digits=1)}, smallest "
      f"{fmt(p['rubric_points_min'], digits=0)}. Edge-case share {fmt(p['edge_share'], True)}.")
    g = d["agreement"]
    if g:
        t = g.get("table") or {}
        a(f"Second grader ({', '.join(g['second_graders']) or 'unnamed'}) on {g['n']} verdicts: Cohen's kappa "
          f"{fmt(g['kappa'])}, Gwet's AC1 {fmt(g.get('ac1'))}, raw agreement {fmt(g['raw_agreement'], True)}; "
          f"judge passes {fmt(g.get('judge_pass_share'), True)} of them.")
        a("")
        a("| | Second grader: pass | Second grader: fail |")
        a("|---|---|---|")
        a(f"| **Judge: pass** | {t.get('both_pass', 0)} | {t.get('judge_only_pass', 0)} |")
        a(f"| **Judge: fail** | {t.get('second_only_pass', 0)} | {t.get('both_fail', 0)} |")
        if g.get("judge_pass_share") is not None and not 0.2 <= g["judge_pass_share"] <= 0.8:
            a("")
            a("Most verdicts fall on one side, so kappa is unstable here (kappa paradox); read AC1 and the "
              "table. Export with both arms and the probes to get more fails into the sheet.")
    else:
        a("Grader agreement: not measured (export a sheet with --export-labels, fill `second_pass`, pass it with --labels).")
    a("")

    a("")
    pr = d["probes"]
    a("### Judge checks\n")
    a(f"Probes: gold answers pass {fmt(pr['gold_pass'], True)}{fmt_ci(*pr['gold_pass_ci'])}; defective answers fail "
      f"{fmt(pr['defect_caught'], True)}, trivial answers fail {fmt(pr['trivial_caught'], True)} "
      f"(sensitivity {fmt(pr['sensitivity'], True)}{fmt_ci(*pr['sensitivity_ci'])}).")
    jv = d["judge_votes"]
    if jv["verdicts"]:
        a(f"Judge votes split on {jv['split']} of {jv['verdicts']} verdicts ({fmt(jv['rate'], True)}).")
    else:
        a("Judge vote splits: not measured (the result files carry no per-verdict votes).")
    wrong = [r for r in pr["cases"] if r["wrong"]]
    if wrong:
        a("")
        a("| Probe | Of case | Kind | Passed / runs |")
        a("|---|---|---|---|")
        for r in wrong:
            a(f"| {r['case']} | {r['of']} | {r['probe']} | {r['passed']} / {r['runs']} |")
    a("")

    a("## 5 Application (usability sessions)\n")
    u = d["usability"]
    if u:
        a("| Variant | Attempts | Task success | Median time (s, successful) | Errors per attempt | SUS (n) |")
        a("|---|---|---|---|---|---|")
        for name, v in sorted(u.items()):
            a(f"| {name} | {v['attempts']} | {fmt(v['task_success'], True)}{fmt_ci(*v['task_success_ci'])} | "
              f"{fmt(v['time_median'], digits=0)} | {fmt(v['errors_per_attempt'])} | {fmt(v['sus'], digits=1)} ({v['sus_n']}) |")
    else:
        a("Not measured: pass a sessions CSV with --usability (template: evals/usability/sessions.template.csv).")
    a("")

    c = d["cost"]
    a("## 6 Cost\n")
    a(f"Mean cost per run with the plugin {fmt(c['cost_with'], digits=4)} USD, without {fmt(c['cost_without'], digits=4)} USD "
      f"(Δ {fmt(c['cost_delta'], digits=4)}). Mean duration {fmt(c['duration_with'], digits=0)} s vs. "
      f"{fmt(c['duration_without'], digits=0)} s; turns {fmt(c['turns_with'], digits=1)} vs. {fmt(c['turns_without'], digits=1)}.\n")
    a("| Skill | SKILL.md body lines | ≈ tokens | Description chars |")
    a("|---|---|---|---|")
    for r in d["static"]:
        a(f"| {r['skill']} | {r['lines']} | {r['approx_tokens']} | {r['description_chars']} |")
    a("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("results", nargs="*", help="aggregate-result.json files from `claude plugin eval --json`")
    ap.add_argument("--config", default=str(ROOT / "evals" / "scorecard.json"))
    ap.add_argument("--labels", help="filled label sheet (second grader) for Cohen's kappa")
    ap.add_argument("--export-labels", metavar="CSV", help="write a label sheet for a second grader and stop")
    ap.add_argument("--second-judge", metavar="MODEL",
                    help="with --export-labels or --labels: let this local Ollama model (another model family, "
                         "e.g. qwen3:32b or gemma3:27b) fill `second_pass` where it is empty")
    ap.add_argument("--ollama-url", default=None,
                    help="Ollama server, as URL or host[:port] (default: $OLLAMA_HOST, else http://127.0.0.1:11434)")
    ap.add_argument("--judge-votes", type=int, default=3,
                    help="samples per verdict for --second-judge; the majority decides (default 3)")
    ap.add_argument("--usability", help="usability sessions CSV")
    ap.add_argument("--out", help="write the Markdown report here instead of stdout")
    ap.add_argument("--json", dest="json_out", help="also write all metrics as JSON")
    ap.add_argument("--gate", action="store_true", help="exit 1 when a gate metric fails")
    ap.add_argument("--strict", action="store_true", help="with --gate: an unmeasured gate metric also fails")
    args = ap.parse_args(argv)

    if args.export_labels:
        cfg = load_config(Path(args.config))
        results, _ = load_results(args.results)
        export_labels(cfg, results, args.export_labels)
        print(f"Wrote {args.export_labels}")
        if not args.second_judge:
            return 0
        args.labels = args.export_labels

    if args.second_judge:
        if not args.labels:
            ap.error("--second-judge needs --export-labels or --labels")
        if SAME_FAMILY.search(args.second_judge):
            print(f"Warning: {args.second_judge} looks like a Claude model; the second grader should be another family.",
                  file=sys.stderr)
        url = ollama_base_url(args.ollama_url)
        try:
            rubrics = result_rubrics(load_results(args.results)[0]) if args.results else {}
            done, skipped, split = second_judge(args.labels, Path(args.config).parent, args.second_judge,
                                                url, max(1, args.judge_votes), rubrics)
        except urllib.error.URLError as e:
            print(f"Ollama at {url} is not reachable ({e.reason}). Is `ollama serve` running? Check with "
                  f"`curl {url}/api/version`; another address goes in --ollama-url "
                  f"(OLLAMA_HOST is {os.environ.get('OLLAMA_HOST')!r}).", file=sys.stderr)
            return 2
        print(f"Second judge ollama:{args.second_judge}: {done} verdicts written, {skipped} skipped "
              f"(no answer text or rubric), {split} with split votes.")
        if args.export_labels:
            return 0

    data = build(args)
    report = render(data)
    if args.out:
        Path(args.out).write_text(report + "\n", encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        print(report)
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

    if args.gate:
        bad = [v for v in data["checks"] if v["gate"] and (v["status"] == "FAIL" or (args.strict and v["status"] == "not measured"))]
        if bad:
            print("Gate failed: " + ", ".join(v["label"] for v in bad), file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
