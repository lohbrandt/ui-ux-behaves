#!/usr/bin/env python3
"""Check the skills against the open Agent Skills format (agentskills.io/specification).

Checks per skills/<dir>/SKILL.md: front matter with `name` (1-64 chars, a-z 0-9 and hyphens, not
starting or ending with a hyphen, equal to the folder name) and `description` (1-1024 chars), no
front matter keys outside the standard, body under ~5000 tokens (estimated as words * 1.3), and
every backticked path to a .md file resolves relative to the skill folder (the suite's convention,
so the skills work when installed side by side in any agent's skills folder).

Usage: python3 tools/check_skills.py [skills-dir]   Exit code 1 on any error.
Standard library only, so it runs anywhere without installing anything.
"""
import pathlib
import re
import sys

STANDARD_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")
PATH_RE = re.compile(r"`((?:\.\./)*[\w./-]*references/[\w.-]+\.md)`")


def front_matter(text):
    if not text.startswith("---\n"):
        return None, text
    end = text.index("\n---", 4)
    raw, body = text[4:end], text[end + 4:]
    fields, key = {}, None
    for line in raw.splitlines():
        m = re.match(r"^([A-Za-z][\w-]*):\s?(.*)$", line)
        if m:
            key = m.group(1)
            fields[key] = m.group(2).strip()
        elif key and line.startswith((" ", "\t")):
            fields[key] += " " + line.strip()
    return fields, body


def check(skills_dir):
    errors = []
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        root = skill_md.parent
        fields, body = front_matter(skill_md.read_text(encoding="utf-8"))
        where = str(skill_md)
        if fields is None:
            errors.append(f"{where}: no YAML front matter")
            continue
        name, desc = fields.get("name", ""), fields.get("description", "")
        if not NAME_RE.match(name) or "--" in name:
            errors.append(f"{where}: invalid name {name!r}")
        if name != root.name:
            errors.append(f"{where}: name {name!r} differs from folder {root.name!r}")
        if not 1 <= len(desc) <= 1024:
            errors.append(f"{where}: description has {len(desc)} chars (1-1024)")
        extra = set(fields) - STANDARD_KEYS
        if extra:
            errors.append(f"{where}: non-standard front matter keys {sorted(extra)}")
        tokens = int(len(body.split()) * 1.3)
        if tokens > 5000:
            errors.append(f"{where}: body about {tokens} tokens (recommended < 5000)")
        for md in [skill_md, *sorted(root.glob("references/*.md"))]:
            for ref in PATH_RE.findall(md.read_text(encoding="utf-8")):
                if not (root / ref).resolve().is_file():
                    errors.append(f"{md}: reference `{ref}` not found from {root.name}/")
    return errors


if __name__ == "__main__":
    base = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "skills")
    found = check(base)
    for e in found:
        print("ERROR", e)
    count = len(list(base.glob("*/SKILL.md")))
    print(f"{count} skills checked, {len(found)} errors")
    sys.exit(1 if found else 0)
