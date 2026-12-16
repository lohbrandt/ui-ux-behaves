#!/usr/bin/env python3
"""Scorecard for the UI/UX Behaves skills.

Turns the output of `claude plugin eval` (aggregate-result.json) into the metrics defined in
evals/README.md: functionality (pass rate, skill lift, normalized gain), triggering (recall,
false trigger rate, precision), breadth (behave-key, sub-skill and context coverage), depth
(rubric points, edge-case share, grader agreement), application (usability sessions) and cost.

This is a maintainer tool. The plugin itself does not load or run it. Python 3.9+, standard
library only.

Examples:
  python3 tools/scorecard.py evals/results/<run>/aggregate-result.json
  python3 tools/scorecard.py run-positive.json run-negative.json --out evals/scorecard-report.md
  python3 tools/scorecard.py run.json --export-labels labels.csv      # sheet for a second grader
  python3 tools/scorecard.py run.json --labels labels.csv --usability sessions.csv --gate
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import statistics
import sys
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


def ok_runs(runs):
    """Runs that reached the agent. Harness failures (auth, setup) are not scored."""
    good = [r for r in runs if not r.get("error")]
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
        if name not in results:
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


def export_labels(cfg, results, path):
    """Sheet for a second, independent grader (a person or another judge model)."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case", "run", "grader", "judge_pass", "judge_explanation", "trace", "second_pass"])
        for name, meta in cfg["cases"].items():
            if meta.get("expect") != "fire" or name not in results:
                continue
            names = llm_grader_names(results[name])
            runs, _ = ok_runs(split_arms(results[name])[0])
            for i, r in enumerate(runs):
                for gname in names:
                    g = grader(r, gname)
                    if g is None:
                        continue
                    w.writerow([name, i, gname, int(bool(g.get("passed"))),
                                (g.get("explanation") or "").replace("\n", " "),
                                r.get("tracePath", ""), ""])


def agreement(path):
    a, b = [], []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s = (row.get("second_pass") or "").strip()
            if s in ("0", "1"):
                a.append(row["judge_pass"].strip() == "1")
                b.append(s == "1")
    kappa, raw = cohen_kappa(a, b)
    return {"n": len(a), "kappa": kappa, "raw_agreement": raw}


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
    st = static_footprint(ROOT)

    dirs = set(case_dirs(evals_dir))
    warnings = []
    for d in sorted(dirs - set(cfg["cases"])):
        warnings.append(f"Eval case `{d}` has no entry in scorecard.json, so it counts nowhere.")
    for c in sorted(set(cfg["cases"]) - dirs):
        warnings.append(f"scorecard.json names `{c}`, but evals/{c}/prompt.md does not exist.")
    for k in br["unknown_keys"]:
        warnings.append(f"Key `{k}` is not in the behave catalog.")
    if func["harness_failures"]:
        warnings.append(f"{func['harness_failures']} run(s) failed in the harness (for example sign-in) and were not scored.")
    for m in meta:
        if m.get("partial"):
            warnings.append(f"{m['file']} is partial ({m.get('partialReason')}).")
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
        "agreement": agr, "usability": usa, "cost": cs, "static": st,
        "checks": verdicts, "warnings": warnings,
    }
    return data


def render(d):
    L = []
    a = L.append
    a("# UI/UX Behaves: skill scorecard\n")
    for m in d["meta"]:
        a(f"- Source: `{m['file']}` (Claude Code {m.get('claudeVersion')}, {m.get('startedAt')}, ablation {m.get('ablation')})")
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
        a(f"Second grader on {g['n']} verdicts: Cohen's kappa {fmt(g['kappa'])}, raw agreement {fmt(g['raw_agreement'], True)}.")
    else:
        a("Grader agreement: not measured (export a sheet with --export-labels, fill `second_pass`, pass it with --labels).")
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
