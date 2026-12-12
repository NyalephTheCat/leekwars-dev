#!/usr/bin/env python3
"""Watch upstream changes that our parity work follows, and say so in issues of this repo.

- leek-wars/leekscript past the commit leekscript-rs's oracle is pinned to;
- leek-wars/leek-wars-generator past the generator oracle's commit, and the LeekScript commit
  the upstream generator pins (its `leekscript` submodule);
- the game data (`data/get-all`): a new `master_version`, with the tables whose hash changed.

Code: one open issue per upstream (label `watch`), updated while upstream stays ahead (a
comment for new commits), closed when the lock catches up. Game data: one issue per new
master_version; the last state seen is kept in the latest one.

Needs `gh` authenticated (GH_TOKEN in Actions). `--dry-run` prints instead of writing.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "NyalephTheCat/leekwars-dev")
OURS = "NyalephTheCat"
LABEL = "watch"
DATA_URL = "https://leekwars.com/api/data/get-all"
USER_AGENT = "leekwars-dev-watcher"
MAX_LISTED = 30

DRY = False


def gh(*args: str, input: str | None = None) -> str:
    p = subprocess.run(["gh", *args], text=True, capture_output=True, input=input)
    if p.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout


def api(path: str):
    return json.loads(gh("api", path))


def lock(repo: str, path: str) -> dict[str, str]:
    """key = value lines of an upstream.lock file in one of our repos."""
    c = api(f"repos/{OURS}/{repo}/contents/{path}")
    text = base64.b64decode(c["content"]).decode()
    return dict(re.findall(r"^\s*([a-z_]+)\s*=\s*(\S+)\s*$", text, re.M))


def head(upstream: str) -> tuple[str, str]:
    r = api(f"repos/{upstream}")
    b = r["default_branch"]
    return b, api(f"repos/{upstream}/commits/{b}")["sha"]


def submodule(upstream: str, path: str, ref: str) -> str | None:
    try:
        c = api(f"repos/{upstream}/contents/{path}?ref={ref}")
    except RuntimeError:
        return None
    return c.get("sha") if c.get("type") == "submodule" else None


def compare(upstream: str, base: str, tip: str) -> dict:
    return api(f"repos/{upstream}/compare/{base}...{tip}")


def issues(state: str) -> list[dict]:
    out = gh("issue", "list", "-R", REPO, "--label", LABEL, "--state", state, "--limit", "200",
             "--json", "number,title,body,state,createdAt")
    return json.loads(out)


def marker(key: str) -> str:
    return f"<!-- watch:{key} -->"


def find(key: str, state: str) -> list[dict]:
    return [i for i in issues(state) if marker(key) in (i["body"] or "")]


def ensure_label() -> None:
    if not DRY:
        gh("label", "create", LABEL, "-R", REPO, "--color", "c5def5", "--force",
           "--description", "Upstream changes seen by the watch workflow")


def create(title: str, body: str) -> None:
    if DRY:
        print(f"[dry-run] create issue: {title}\n{body}\n")
        return
    url = gh("issue", "create", "-R", REPO, "--title", title, "--label", LABEL,
             "--body-file", "-", input=body).strip()
    print(f"created {url}")


def edit(number: int, title: str, body: str) -> None:
    if DRY:
        print(f"[dry-run] edit #{number}: {title}")
        return
    gh("issue", "edit", str(number), "-R", REPO, "--title", title, "--body-file", "-", input=body)


def comment(number: int, body: str) -> None:
    if DRY:
        print(f"[dry-run] comment #{number}:\n{body}\n")
        return
    gh("issue", "comment", str(number), "-R", REPO, "--body-file", "-", input=body)


def close(number: int, why: str) -> None:
    if DRY:
        print(f"[dry-run] close #{number}: {why}")
        return
    gh("issue", "close", str(number), "-R", REPO, "--comment", why)


def commit_lines(cmp: dict) -> list[str]:
    commits = cmp.get("commits", [])
    lines = []
    for c in commits[-MAX_LISTED:][::-1]:
        msg = c["commit"]["message"].splitlines()[0]
        date = c["commit"]["committer"]["date"][:10]
        lines.append(f"- [`{c['sha'][:7]}`]({c['html_url']}) {date} {msg}")
    if len(commits) > MAX_LISTED or cmp.get("ahead_by", 0) > len(commits):
        lines.append(f"- … ({cmp['ahead_by']} in all)")
    return lines


def watch_code(key: str, upstream: str, ours: str, base: str, todo: str) -> None:
    branch, tip = head(upstream)
    open_ = find(key, "open")
    if base == tip:
        for i in open_:
            close(i["number"], f"{ours} is at upstream {tip[:7]} again.")
        print(f"{key}: up to date ({tip[:7]})")
        return
    cmp = compare(upstream, base, tip)
    ahead = cmp.get("ahead_by", 0)
    if ahead == 0:
        print(f"{key}: our lock {base[:7]} is not behind {branch} {tip[:7]} "
              f"(status {cmp.get('status')})")
        for i in open_:
            close(i["number"], f"{ours} is no longer behind upstream.")
        return
    title = f"{upstream}: {ahead} commits past {ours} ({base[:7]})"
    body = "\n".join([
        marker(key), f"<!-- head:{tip} -->", "",
        f"[{upstream}](https://github.com/{upstream}) `{branch}` is at `{tip[:7]}`, "
        f"{ahead} commits past `{base[:7]}`, the commit {ours} follows "
        f"([compare]({cmp['html_url']})).", "",
        *commit_lines(cmp), "", f"**To do**: {todo}", "",
        "_Updated by the `watch` workflow; closed when the lock catches up._",
    ])
    if not open_:
        create(title, body)
        return
    issue = open_[0]
    m = re.search(r"<!-- head:([0-9a-f]+) -->", issue["body"] or "")
    if m and m.group(1) == tip:
        print(f"{key}: #{issue['number']} already reports {tip[:7]}")
        return
    new = compare(upstream, m.group(1), tip) if m else cmp
    edit(issue["number"], title, body)
    comment(issue["number"], "\n".join([
        f"New upstream commits (now {ahead} past `{base[:7]}`):", "", *commit_lines(new)]))


def watch_submodule(key: str, upstream: str, path: str, ours: str, base: str, todo: str) -> None:
    branch, tip = head(upstream)
    pinned = submodule(upstream, path, tip)
    open_ = find(key, "open")
    if pinned is None or pinned == base:
        for i in open_:
            close(i["number"], f"{upstream} pins `{path}` at `{base[:7]}` again.")
        print(f"{key}: {upstream} pins {path} at {(pinned or '?')[:7]} (ours {base[:7]})")
        return
    title = f"{upstream} now pins LeekScript {pinned[:7]} ({ours}: {base[:7]})"
    body = "\n".join([
        marker(key), f"<!-- head:{pinned} -->", "",
        f"`{branch}` of [{upstream}](https://github.com/{upstream}) pins its `{path}` submodule "
        f"at [`{pinned[:7]}`](https://github.com/leek-wars/leekscript/commit/{pinned}); "
        f"{ours} records `{base[:7]}`.", "", f"**To do**: {todo}", "",
        "_Updated by the `watch` workflow; closed when the lock catches up._",
    ])
    if not open_:
        create(title, body)
    elif marker_head(open_[0]) != pinned:
        edit(open_[0]["number"], title, body)
        comment(open_[0]["number"], f"The upstream generator now pins `{pinned[:7]}`.")
    else:
        print(f"{key}: #{open_[0]['number']} already reports {pinned[:7]}")


def marker_head(issue: dict) -> str | None:
    m = re.search(r"<!-- head:([0-9a-f]+) -->", issue["body"] or "")
    return m.group(1) if m else None


def watch_data() -> None:
    req = urllib.request.Request(DATA_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    master, hashes = data["master_version"], data.get("hashes", {})
    key = "game-data"
    seen = find(key, "all")
    seen.sort(key=lambda i: i["createdAt"], reverse=True)
    prev = None
    if seen:
        m = re.search(r"<!-- state:(\{.*?\}) -->", seen[0]["body"] or "", re.S)
        prev = json.loads(m.group(1)) if m else None
    if prev and prev.get("master_version") == master:
        print(f"{key}: master_version {master} already recorded in #{seen[0]['number']}")
        return
    state = json.dumps({"master_version": master, "hashes": hashes}, sort_keys=True)
    lines = [marker(key), f"<!-- state:{state} -->", ""]
    if prev:
        old = prev.get("hashes", {})
        changed = sorted(k for k in set(old) | set(hashes) if old.get(k) != hashes.get(k))
        title = f"Game data {master}: {', '.join(changed) or 'no table hash'} changed"
        lines += [f"`data/get-all` reports master_version `{master}` "
                  f"(previously `{prev['master_version']}`).", "",
                  "Tables whose hash changed: " + (", ".join(f"`{c}`" for c in changed)
                                                   or "none (only the master version)")]
    else:
        title = f"Game data {master} (first record of the watcher)"
        lines += [f"`data/get-all` reports master_version `{master}`. First record: compare "
                  "it with the latest snapshot in leekwars-private (`data/game/`)."]
    lines += ["", "**To do**: `cargo xtask fetch-data` then `cargo xtask diff-data` in "
              "leekwars-core; regenerate codes if constants changed; check the fight manifest "
              "(functions, constants) and the generator's rules for changed items.", "",
              "_Opened by the `watch` workflow; it keeps the last state seen in its newest issue._"]
    create(title, "\n".join(lines))


def main() -> int:
    global DRY
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    DRY = a.dry_run
    ensure_label()
    failures = 0
    ls = lock("leekscript-rs", "oracle/upstream.lock")
    gen = lock("leekwars-generator", "oracle/upstream.lock")
    jobs = [
        lambda: watch_code("leekscript", "leek-wars/leekscript", "leekscript-rs's oracle",
                           ls["commit"],
                           "`cargo xtask oracle build --pin` and conformance in leekscript-rs; "
                           "spec and runtime changes for what moved."),
        lambda: watch_code("generator", "leek-wars/leek-wars-generator",
                           "leekwars-generator's oracle", gen["commit"],
                           "`cargo xtask oracle build --pin` in leekwars-generator, then the "
                           "oracle comparisons (`cargo xtask oracle compare`)."),
        lambda: watch_submodule("generator-leekscript", "leek-wars/leek-wars-generator",
                                "leekscript", "leekwars-generator's oracle",
                                gen["leekscript_commit"],
                                "parity of leekscript-rs with that LeekScript commit, then "
                                "rebuild the generator oracle."),
        watch_data,
    ]
    for job in jobs:
        try:
            job()
        except Exception as e:  # one failing watch must not hide the others
            failures += 1
            print(f"error: {e}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
