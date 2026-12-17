#!/usr/bin/env python
"""Collect reproducible evidence logs into docs/evidence/.

Usage:
    python tools/collect_evidence.py \
        --base-url https://hn-sage-production.up.railway.app

Produces:
    docs/evidence/pytest.txt        - full pytest -v output
    docs/evidence/health.json       - live /health JSON
    docs/evidence/health_meta.txt   - when and where health was captured
    docs/evidence/secret_scan.txt   - tracked .env check + git-history secret scan
    docs/evidence/git.txt           - branch, HEAD, status, last commits
    docs/evidence/index_check.txt   - local FAISS/mapping check (if data exists)
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "evidence"
OUT.mkdir(parents=True, exist_ok=True)


def run(cmd):
    return subprocess.run(
        cmd,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )



def write(name: str, text: str) -> None:
    (OUT / name).write_text(text, encoding="utf-8")
    print(f"wrote docs/evidence/{name}")


def collect_git() -> None:
    parts = []
    for label, args in [
        ("branch", ["git", "rev-parse", "--abbrev-ref", "HEAD"]),
        ("head", ["git", "rev-parse", "HEAD"]),
        ("status", ["git", "status", "--short"]),
        ("last commits", ["git", "log", "--oneline", "-5"]),
    ]:
        res = run(args)
        parts.append(f"$ {' '.join(args)}\n{res.stdout}{res.stderr}".rstrip())
    write("git.txt", "\n\n".join(parts) + "\n")


def collect_secret_scan() -> None:
    tracked = run(["git", "ls-files"]).stdout.splitlines()
    env_tracked = [p for p in tracked if p == ".env" or p.endswith("/.env")]
    patterns = {
        "openai/deepseek key": re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
        "aws access key": re.compile(r"AKIA[0-9A-Z]{16}"),
        "github token": re.compile(r"ghp_[A-Za-z0-9]{36}"),
        "private key block": re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY"),
    }
    log = run(["git", "log", "--all", "-p"]).stdout
    hits = []
    current = ""
    for line in log.splitlines():
        if line.startswith("commit "):
            current = line.split()[1][:12]
        for name, rx in patterns.items():
            if rx.search(line):
                hits.append((current, name))

    lines = [
        f"Secret scan - {dt.datetime.now().isoformat(timespec='seconds')}",
        f"HEAD: {run(['git', 'rev-parse', 'HEAD']).stdout.strip()}",
        f"Tracked .env files: {env_tracked or 'none'}",
        f"High-risk pattern matches in git history: {len(hits)}",
    ]
    for commit, name in hits[:50]:
        lines.append(f"  commit={commit} pattern={name} (value redacted)")
    write("secret_scan.txt", "\n".join(lines) + "\n")
    print(f"  secret scan: {len(hits)} match(es)")


def collect_health(base_url: str) -> None:
    url = base_url.rstrip("/") + "/health"
    try:
        res = requests.get(url, timeout=60)
        res.raise_for_status()
        body = res.json()
        write("health.json", json.dumps(body, indent=2) + "\n")
        write(
            "health_meta.txt",
            f"captured_at={dt.datetime.now().isoformat(timespec='seconds')}\n"
            f"url={url}\nstatus={res.status_code}\n",
        )
        print("  health:", json.dumps(body))
    except Exception as exc:
        write(
            "health_meta.txt",
            f"captured_at={dt.datetime.now().isoformat(timespec='seconds')}\n"
            f"url={url}\nerror={exc}\n",
        )
        print("  health: FAILED:", exc)


def collect_pytest() -> None:
    proc = run([sys.executable, "-m", "pytest", "tests", "-v"])
    text = proc.stdout + ("\n--- stderr ---\n" + proc.stderr if proc.stderr else "")
    write("pytest.txt", text)
    tail = [line for line in proc.stdout.splitlines() if "passed" in line or "failed" in line]
    print("  pytest:", tail[-1] if tail else f"exit {proc.returncode}")


def collect_index_check() -> None:
    db = ROOT / "data" / "hn.db"
    fx = ROOT / "data" / "hn.faiss"
    if not (db.exists() and fx.exists()):
        write("index_check.txt", "skipped: data/hn.db or data/hn.faiss not present locally\n")
        return
    proc = run([sys.executable, "tools/check_index.py"])
    write("index_check.txt", (proc.stdout + proc.stderr).strip() + "\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="https://hn-sage-production.up.railway.app")
    parser.add_argument("--skip-pytest", action="store_true")
    args = parser.parse_args()

    collect_git()
    collect_secret_scan()
    collect_health(args.base_url)
    if not args.skip_pytest:
        collect_pytest()
    collect_index_check()
    print("done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
