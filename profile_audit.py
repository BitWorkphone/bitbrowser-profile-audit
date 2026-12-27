#!/usr/bin/env python3
"""Read-only audit of BitBrowser profiles through the Local API.

The script calls one endpoint, POST /browser/list, and checks names and notes.
It never opens, creates, edits, closes or deletes a profile.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
import tomllib
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

PAGE_SIZE = 100
KEEP = ("id", "seq", "name", "remark", "groupId")
DEFAULTS = {
    "name_pattern": r"^[A-Z]{2,5}-[a-z0-9-]+$",
    "require_note": True,
    "max_name_length": 40,
    "secret_words": ["password", "passwd", "pwd", "2fa", "secret", "token"],
}


def check_base_url(url: str) -> str:
    host = urlparse(url).hostname
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit(f"Refusing to send the API token to {host!r}: the Local API runs on this computer.")
    return url.rstrip("/")


def fetch_page(base: str, token: str, page: int) -> list[dict]:
    body = json.dumps({"page": page, "pageSize": PAGE_SIZE, "sort": "asc"}).encode()
    req = urllib.request.Request(
        f"{base}/browser/list", data=body, method="POST",
        headers={"Content-Type": "application/json", "x-api-key": token},
    )
    with urllib.request.urlopen(req, timeout=15) as res:
        reply = json.load(res)
    if not reply.get("success"):
        raise RuntimeError(reply.get("msg") or "the Local API returned success: false")
    data = reply.get("data") or {}
    rows = data if isinstance(data, list) else data.get("list") or []
    return [{k: row.get(k) for k in KEEP} for row in rows]


def fetch_all(base: str, token: str, pause: float = 0.5) -> list[dict]:
    profiles, page = [], 0
    while True:
        rows = fetch_page(base, token, page)
        profiles += rows
        if len(rows) < PAGE_SIZE:
            return profiles
        page += 1
        time.sleep(pause)


def audit(profiles: list[dict], rules: dict) -> list[dict]:
    pattern = re.compile(rules["name_pattern"])
    by_name: dict[str, list] = defaultdict(list)
    findings = []

    def add(p: dict, rule: str, detail: str) -> None:
        findings.append({"seq": p["seq"], "name": p["name"] or "", "rule": rule, "detail": detail})

    for p in profiles:
        name, note = (p["name"] or "").strip(), (p["remark"] or "").strip()
        if not name:
            add(p, "empty-name", "give the profile a name")
        else:
            by_name[name.lower()].append(p)
            if not pattern.match(name):
                add(p, "name-pattern", f"does not match {rules['name_pattern']}")
            if len(name) > rules["max_name_length"]:
                add(p, "long-name", f"{len(name)} characters, limit {rules['max_name_length']}")
        if rules["require_note"] and not note:
            add(p, "empty-note", "add owner and purpose")
        if any(w in note.lower() for w in rules["secret_words"]):
            add(p, "secret-in-note", "move credentials to a password manager")
    for same in by_name.values():
        if len(same) > 1:
            for p in same:
                add(p, "duplicate-name", f"{len(same)} profiles share this name")
    return sorted(findings, key=lambda f: (f["rule"], f["seq"] or 0))


def load_rules(path: str | None) -> dict:
    rules = dict(DEFAULTS)
    if path:
        with open(path, "rb") as f:
            custom = tomllib.load(f)
        unknown = set(custom) - set(DEFAULTS)
        if unknown:
            raise SystemExit(f"Unknown rule in {path}: {', '.join(sorted(unknown))}")
        rules.update(custom)
    return rules


def show(findings: list[dict], total: int, fmt: str, out) -> None:
    if fmt == "json":
        json.dump({"profiles": total, "findings": findings}, out, ensure_ascii=False, indent=2)
        out.write("\n")
    elif fmt == "csv":
        w = csv.DictWriter(out, fieldnames=["seq", "name", "rule", "detail"])
        w.writeheader()
        w.writerows(findings)
    else:
        for f in findings:
            out.write(f"#{f['seq']:<5} {f['name'][:28]:<28} {f['rule']:<15} {f['detail']}\n")
        out.write(f"{total} profiles checked, {len(findings)} findings\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Read-only audit of BitBrowser profile names and notes.")
    ap.add_argument("--url", default=os.environ.get("BITBROWSER_URL", "http://127.0.0.1:54345"))
    ap.add_argument("--rules", help="TOML file with your own rules")
    ap.add_argument("--from-file", help="audit a saved JSON list instead of calling the API")
    ap.add_argument("--format", choices=("text", "csv", "json"), default="text")
    args = ap.parse_args(argv)
    rules = load_rules(args.rules)

    if args.from_file:
        rows = json.loads(Path(args.from_file).read_text(encoding="utf-8"))
        profiles = [{k: row.get(k) for k in KEEP} for row in rows]
    else:
        base = check_base_url(args.url)
        token = os.environ.get("BITBROWSER_TOKEN")
        if not token:
            raise SystemExit("Set BITBROWSER_TOKEN first (Settings > Browser Settings > Local API).")
        try:
            profiles = fetch_all(base, token)
        except urllib.error.HTTPError as e:
            raise SystemExit(f"The Local API answered HTTP {e.code}. Check the token.")
        except urllib.error.URLError as e:
            raise SystemExit(f"No answer from {base}: is BitBrowser running? ({e.reason})")
        except RuntimeError as e:
            raise SystemExit(f"Local API error: {e}")

    findings = audit(profiles, rules)
    show(findings, len(profiles), args.format, sys.stdout)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
