#!/usr/bin/env python3
"""Thesis scout: finds doctoral theses on UI/UX in open archives and proposes rule changes.

The scout only proposes. It never edits the skills: a person reads the report, decides, and a
change lands the usual way (PR against `develop`, then the evals).

One run, step by step:
1. Search open archives for theses: OpenAlex (type `dissertation`, indexes university
   repositories worldwide, free) and arXiv (papers whose comment says thesis or dissertation).
   No paid sources.
2. Skip theses already read in an earlier run (`state/seen.json`), so every run reads new ones.
3. A local Ollama model reads each abstract next to the behave catalog and answers in JSON:
   which behave key the thesis speaks to, what it found, a word-for-word quote as proof, and a
   proposal for the rule.
4. Every finding is checked without a model: the key must exist in the catalog (or be `new`),
   and the quote must appear word for word in the abstract. Findings that fail are dropped, so
   the model cannot invent evidence.
5. Optional second opinion from another local model (`--check-model`): does the quote really
   carry the claim?
6. The report goes to `runs/<date-time>/report.md` (+ `findings.jsonl`). New search terms the
   model suggests go to `state/queries-learned.txt` and are used next time: the scout grows.

    python3 tools/thesis-scout/scout.py --limit 20                         # qwen3.8:27b
    python3 tools/thesis-scout/scout.py --limit 20 --check-model gemma4:26b-mlx
    python3 tools/thesis-scout/scout.py --limit 20 --dry-run               # search only, no model
    OPENALEX_API_KEY=... python3 tools/thesis-scout/scout.py               # free key, more calls a day

Standard library only. Costs: nothing (local model, open APIs). OpenAlex gives about 100 searches
a day without a key and 10x with a free key; arXiv asks for one request every 3 seconds.
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "tools"))
from scorecard import _opener, ollama_base_url  # noqa: E402

CATALOG = REPO / "skills/ui-ux/references/behave-catalog.md"
USER_AGENT = "ui-ux-behaves-thesis-scout/0.1 (open-source research tool)"
EFFECTS = ["supports", "extends", "contradicts", "new"]
EVIDENCE = ["experiment", "field study", "survey or interviews", "literature review", "design or prototype", "opinion"]
EVIDENCE_WEIGHT = {"experiment": 3, "field study": 3, "survey or interviews": 2, "literature review": 2,
                   "design or prototype": 1, "opinion": 0}
MIN_QUOTE = 25


# ---------------------------------------------------------------- catalog and state

def load_catalog(path=CATALOG):
    """Behave keys from the catalog table: {key: 'phase, semantics, skill'}."""
    keys = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| `([a-zA-Z]+\.[a-zA-Z.]+)` \| ([^|]*)\| ([^|]*)\| ([^|]*)\| ([^|]*)\|", line)
        if m:
            key, phase, sem, _trigger, skill = (p.strip() for p in m.groups())
            keys[key] = f"{phase}, {sem}, {skill}"
    return keys


def read_lines(path):
    if not path.exists():
        return []
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def load_seen(state):
    p = state / "seen.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def save_seen(state, seen):
    state.mkdir(parents=True, exist_ok=True)
    (state / "seen.json").write_text(json.dumps(seen, indent=1, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------- sources

def http_get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8")


def abstract_from_index(inv):
    """OpenAlex stores abstracts as {word: [positions]}; rebuild the text."""
    if not inv:
        return ""
    pos = {}
    for word, places in inv.items():
        for i in places:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


HCI_SUBFIELD = "1709"  # OpenAlex subfield "Human-Computer Interaction"; without it a search for
# "inline validation forms" returns theses on metrology and jet engines.


def openalex_url(query, n, api_key=None, since=2010, hci_only=True):
    """All words of the query must occur in title or abstract (AND), in HCI theses only."""
    words = [w for w in re.findall(r"[\w-]+", query) if len(w) > 2]
    flt = [f"type:dissertation", "has_abstract:true", f"from_publication_date:{since}-01-01",
           "title_and_abstract.search:" + " AND ".join(words)]
    if hci_only:
        flt.append(f"primary_topic.subfield.id:{HCI_SUBFIELD}")
    params = {
        "filter": ",".join(flt),
        "select": "id,doi,title,publication_year,language,abstract_inverted_index,authorships,primary_location",
        "per_page": str(n),
    }
    if api_key:
        params["api_key"] = api_key
    return "https://api.openalex.org/works?" + urllib.parse.urlencode(params)


def parse_openalex(data, query):
    out = []
    for w in data.get("results", []):
        inst, author = "", ""
        for a in w.get("authorships") or []:
            author = author or (a.get("author") or {}).get("display_name", "")
            for i in a.get("institutions") or []:
                inst = inst or i.get("display_name", "")
        loc = w.get("primary_location") or {}
        out.append({
            "id": w.get("id", ""),
            "source": "OpenAlex",
            "title": w.get("title") or "",
            "year": w.get("publication_year"),
            "author": author,
            "institution": inst or ((loc.get("source") or {}).get("display_name") or ""),
            "language": w.get("language") or "",
            "link": loc.get("landing_page_url") or w.get("doi") or w.get("id", ""),
            "abstract": abstract_from_index(w.get("abstract_inverted_index")),
            "query": query,
        })
    return out


def search_openalex(query, n, api_key=None, hci_only=True):
    return parse_openalex(json.loads(http_get(openalex_url(query, n, api_key, hci_only=hci_only))), query)


ATOM = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
THESIS_RE = re.compile(r"\b(ph\.?\s?d|doctoral|dissertation|thesis)\b", re.I)


def arxiv_url(query, n):
    words = " AND ".join(f"abs:{w}" for w in re.findall(r"[A-Za-z]{4,}", query)[:2])
    sq = f"cat:cs.HC AND ({words}) AND (co:thesis OR co:dissertation)"  # HCI only, not physics
    return "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": sq, "max_results": str(n), "sortBy": "relevance"})


def parse_arxiv(xml_text, query):
    out = []
    root = ET.fromstring(xml_text)
    for e in root.findall("a:entry", ATOM):
        comment = (e.findtext("arxiv:comment", "", ATOM) or "")
        if not THESIS_RE.search(comment):
            continue  # a paper, not a thesis
        authors = [a.findtext("a:name", "", ATOM) for a in e.findall("a:author", ATOM)]
        out.append({
            "id": (e.findtext("a:id", "", ATOM) or "").strip(),
            "source": "arXiv",
            "title": " ".join((e.findtext("a:title", "", ATOM) or "").split()),
            "year": int((e.findtext("a:published", "0000", ATOM) or "0000")[:4]),
            "author": authors[0] if authors else "",
            "institution": " ".join(comment.split())[:120],
            "language": "en",
            "link": (e.findtext("a:id", "", ATOM) or "").strip(),
            "abstract": " ".join((e.findtext("a:summary", "", ATOM) or "").split()),
            "query": query,
        })
    return out


def search_arxiv(query, n):
    time.sleep(3)  # arXiv terms of use: one request every three seconds
    return parse_arxiv(http_get(arxiv_url(query, n)), query)


def gather(queries, limit, seen, api_key=None, per_query=3, use_arxiv=True, hci_only=True, log=print):
    """Round-robin over the queries until `limit` new theses with a usable abstract are found."""
    found, ids = [], set(seen)
    for q in queries:
        batches = []
        try:
            batches.append(search_openalex(q, per_query, api_key, hci_only))
        except (urllib.error.URLError, OSError, ValueError) as err:
            log(f"  OpenAlex failed for '{q}': {err}")
        if use_arxiv:
            try:
                batches.append(search_arxiv(q, 2))
            except (urllib.error.URLError, OSError, ET.ParseError) as err:
                log(f"  arXiv failed for '{q}': {err}")
        new = 0
        for batch in batches:
            for t in batch:
                if t["id"] in ids or len(t["abstract"]) < 300:
                    continue
                ids.add(t["id"])
                found.append(t)
                new += 1
                if len(found) >= limit:
                    log(f"  '{q}': {new} new")
                    return found
        log(f"  '{q}': {new} new")
    return found


# ---------------------------------------------------------------- reading with a local model

SYSTEM = (
    "You are a careful research assistant for a UI/UX rule suite whose first principle is 'human "
    "first': rules exist for the person using the screen. You read the abstract of one doctoral "
    "thesis and say what it means for the rules. Rules set safe defaults the person can switch; "
    "they never ban. Only report what the abstract itself says. Every finding needs a quote copied "
    "word for word from the abstract. If the thesis has no finding about how a screen should "
    "behave for people, set relevant to false and return no findings. Reply only with JSON."
)


def build_prompt(thesis, catalog):
    keys = "\n".join(f"- {k}: {v}" for k, v in catalog.items())
    return (
        f"Behave keys of the rule suite (key: phase, semantics, sub-skill):\n{keys}\n\n"
        f"Thesis: {thesis['title']} ({thesis['year']}, {thesis['institution']})\n"
        f"Abstract:\n<<<\n{thesis['abstract']}\n>>>\n\n"
        "For each finding give: key (one key from the list, or 'new' if no key fits), claim (one "
        "sentence: what the thesis found), quote (copied word for word from the abstract, at least "
        "one full clause), effect (supports / extends / contradicts the current rules, or new), "
        "evidence (how the thesis got its result), proposal (one sentence: what the rule should "
        "say; a safe default, never a ban). At most 3 findings, best first. Also suggest up to 2 "
        "short search terms (2 or 3 words) for finding more theses like this one."
    )


SCHEMA = {
    "type": "object",
    "properties": {
        "relevant": {"type": "boolean"},
        "why": {"type": "string"},
        "findings": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "key": {"type": "string"},
                "claim": {"type": "string"},
                "quote": {"type": "string"},
                "effect": {"type": "string", "enum": EFFECTS},
                "evidence": {"type": "string", "enum": EVIDENCE},
                "proposal": {"type": "string"},
            },
            "required": ["key", "claim", "quote", "effect", "evidence", "proposal"]}},
        "new_queries": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["relevant", "why", "findings", "new_queries"],
}


def ollama_json(url, model, system, prompt, schema, timeout=900, num_ctx=16384):
    body = {
        "model": model, "stream": False, "think": False,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        "format": schema,
        "options": {"temperature": 0, "seed": 1, "num_ctx": num_ctx},
    }
    req = urllib.request.Request(url.rstrip("/") + "/api/chat", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with _opener(url).open(req, timeout=timeout) as r:
        content = json.loads(r.read().decode("utf-8"))["message"]["content"]
    return json.loads(content)


CHECK_SYSTEM = "You check one claim against one quote from a thesis abstract. Reply only with JSON."
CHECK_SCHEMA = {"type": "object", "properties": {"carries": {"type": "boolean"}, "reason": {"type": "string"}},
                "required": ["carries", "reason"]}


def second_opinion(url, model, finding, thesis):
    prompt = (f"Abstract:\n<<<\n{thesis['abstract']}\n>>>\n\nQuote: \"{finding['quote']}\"\n"
              f"Claim: {finding['claim']}\n\nDoes the quote, read in the abstract, really carry the "
              "claim (not more, not less)? Return {\"carries\": true or false, \"reason\": one sentence}.")
    return ollama_json(url, model, CHECK_SYSTEM, prompt, CHECK_SCHEMA)


# ---------------------------------------------------------------- checks without a model

def norm(text):
    text = unicodedata.normalize("NFKC", html.unescape(text)).lower()
    text = re.sub(r"[\u2018\u2019\u201c\u201d\"'`]", "", text)
    return re.sub(r"\s+", " ", text).strip(" .…")


def check_finding(f, abstract, catalog):
    """Reason the finding is dropped, or None when it holds."""
    key = (f.get("key") or "").strip().strip("`")
    if key != "new" and key not in catalog:
        return f"unknown key '{key}'"
    quote = norm(f.get("quote") or "")
    if len(quote) < MIN_QUOTE:
        return "quote too short"
    if quote not in norm(abstract):
        return "quote not in abstract"
    if f.get("effect") not in EFFECTS or f.get("evidence") not in EVIDENCE:
        return "bad effect or evidence value"
    f["key"] = key
    return None


def score(f):
    return EVIDENCE_WEIGHT.get(f["evidence"], 0) + (1 if f["effect"] in ("contradicts", "new") else 0)


# ---------------------------------------------------------------- report

def report_md(meta, kept, dropped, irrelevant, learned):
    lines = [f"# Thesis scout report {meta['started']}", "",
             f"Model `{meta['model']}`" + (f", second opinion `{meta['check_model']}`" if meta.get("check_model") else "")
             + f". Theses read: {meta['read']}, relevant: {meta['relevant']}, findings kept: {len(kept)}, "
             f"dropped by the checks: {len(dropped)}.", "",
             "These are proposals only. Nothing in the skills was changed.", ""]
    if kept:
        lines += ["## Findings (strongest evidence first)", ""]
    for i, (f, t) in enumerate(kept, 1):
        second = ""
        if "second" in f:
            second = (" · second opinion: " + ("agrees" if f["second"].get("carries") else "DOUBTS")
                      + f" ({f['second'].get('reason', '')})")
        lines += [f"### {i}. `{f['key']}`: {f['effect']} ({f['evidence']})", "",
                  f"**Finding:** {f['claim']}", "",
                  f"**Proposal:** {f['proposal']}", "",
                  f"> {f['quote']}", "",
                  f"Source: [{t['title']}]({t['link']}), {t['author']}, {t['institution']}, {t['year']} "
                  f"({t['source']}){second}", ""]
    if dropped:
        lines += ["## Dropped by the checks", ""]
        lines += [f"- {reason}: `{f.get('key')}` in \"{t['title'][:80]}\"" for f, t, reason in dropped]
        lines.append("")
    if irrelevant:
        lines += ["## Read, nothing for the rules", ""]
        lines += [f"- [{t['title'][:100]}]({t['link']}): {why}" for t, why in irrelevant]
        lines.append("")
    if learned:
        lines += ["## New search terms for next time", ""] + [f"- {q}" for q in learned] + [""]
    return "\n".join(lines)


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--limit", type=int, default=20, help="new theses to read (default 20)")
    ap.add_argument("--model", default="qwen3.8:27b")
    ap.add_argument("--check-model", help="second local model that checks each kept finding")
    ap.add_argument("--ollama", help="Ollama URL (default: OLLAMA_HOST or 127.0.0.1:11434)")
    ap.add_argument("--api-key", help="OpenAlex API key (or env OPENALEX_API_KEY)")
    ap.add_argument("--no-arxiv", action="store_true")
    ap.add_argument("--any-field", action="store_true", help="search all OpenAlex theses, not only HCI")
    ap.add_argument("--candidates", help="read theses from this JSON file instead of searching")
    ap.add_argument("--dry-run", action="store_true", help="search and list only, no model")
    ap.add_argument("--no-grow", action="store_true", help="do not learn new search terms")
    ap.add_argument("--state", default=str(HERE / "state"))
    ap.add_argument("--out", default=str(HERE / "runs"))
    args = ap.parse_args(argv)

    api_key = args.api_key or os.environ.get("OPENALEX_API_KEY")
    state, catalog = Path(args.state), load_catalog()
    seen = load_seen(state)
    learned_file = state / "queries-learned.txt"
    queries = read_lines(HERE / "queries.txt") + read_lines(learned_file)
    started = dt.datetime.now().strftime("%Y-%m-%d-%H%M")
    print(f"{len(catalog)} behave keys, {len(queries)} search terms, {len(seen)} theses read before.")

    if args.candidates:
        theses = [t for t in json.loads(Path(args.candidates).read_text(encoding="utf-8")) if t["id"] not in seen]
        theses = theses[:args.limit]
    else:
        print("Searching ...")
        theses = gather(queries, args.limit, seen, api_key, use_arxiv=not args.no_arxiv, hci_only=not args.any_field)
    print(f"{len(theses)} new theses.")
    if not theses:
        print("Nothing new to read. Add search terms to queries.txt or raise --limit.")
        return 0
    run_dir = Path(args.out) / started
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "theses.json").write_text(json.dumps(theses, indent=1, ensure_ascii=False), encoding="utf-8")
    if args.dry_run:
        for t in theses:
            print(f"- {t['year']} {t['title'][:90]} ({t['source']}, {t['institution'][:40]})")
        print(f"Saved to {run_dir / 'theses.json'}")
        return 0

    url = ollama_base_url(args.ollama)
    kept, dropped, irrelevant, new_q, read = [], [], [], [], 0
    with (run_dir / "findings.jsonl").open("w", encoding="utf-8") as log:
        for n, t in enumerate(theses, 1):
            print(f"[{n}/{len(theses)}] {t['title'][:80]}")
            try:
                ans = ollama_json(url, args.model, SYSTEM, build_prompt(t, catalog), SCHEMA)
            except (urllib.error.URLError, OSError, ValueError, KeyError) as err:
                print(f"  model failed: {err}")
                continue  # not marked as seen, so the next run tries again
            seen[t["id"]] = {"title": t["title"], "run": started}
            read += 1
            log.write(json.dumps({"thesis": t["id"], "answer": ans}, ensure_ascii=False) + "\n")
            if not ans.get("relevant") or not ans.get("findings"):
                irrelevant.append((t, ans.get("why", "")))
                continue
            for f in ans["findings"][:3]:
                reason = check_finding(f, t["abstract"], catalog)
                if reason:
                    dropped.append((f, t, reason))
                    continue
                if args.check_model:
                    try:
                        f["second"] = second_opinion(url, args.check_model, f, t)
                    except (urllib.error.URLError, OSError, ValueError, KeyError) as err:
                        f["second"] = {"carries": None, "reason": f"check failed: {err}"}
                kept.append((f, t))
            new_q += [q.strip() for q in ans.get("new_queries", []) if 3 <= len(q.strip()) <= 80]
    save_seen(state, seen)

    learned = []
    if not args.no_grow:
        known = {q.lower() for q in queries}
        for q in new_q:
            if q.lower() not in known and len(learned) < 10:
                known.add(q.lower())
                learned.append(q)
        if learned:
            state.mkdir(parents=True, exist_ok=True)
            with learned_file.open("a", encoding="utf-8") as fh:
                fh.write("".join(q + "\n" for q in learned))

    kept.sort(key=lambda ft: -score(ft[0]))
    meta = {"started": started, "model": args.model, "check_model": args.check_model,
            "read": read, "relevant": read - len(irrelevant)}
    report = report_md(meta, kept, dropped, irrelevant, learned)
    (run_dir / "report.md").write_text(report, encoding="utf-8")
    print(f"\n{len(kept)} findings kept, {len(dropped)} dropped, {len(irrelevant)} theses without a finding.")
    print(f"Report: {run_dir / 'report.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
