# -*- coding: utf-8 -*-
import os, re, urllib.request, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
TASKS = os.path.join(ROOT, "subscriptions", "tasks.scripts")
CAND = os.path.join(ROOT, "subscriptions", "tasks.candidates.scripts")
LOG = os.path.join(ROOT, "sync-log.txt")
UP = "https://raw.githubusercontent.com/fmz200/wool_scripts/main/Loon/script/tasks.scripts"

FOLLOW = {"懂球帝", "网易云音乐", "加油广东", "叮咚买菜"}


def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "loon-signin-sync"})
    return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")


def tag_of(line):
    m = re.search(r"tag=([^,]+)", line)
    return m.group(1).strip() if m else "?"


def main():
    up = get(UP)
    cur = open(TASKS, encoding="utf-8").read()
    lines = cur.splitlines()
    uplines = [l for l in up.splitlines() if "cron " in l and "script-path=" in l]
    ut = {tag_of(l): l.strip() for l in uplines}
    changed, out = [], []
    for l in lines:
        t = tag_of(l) if "cron " in l else ""
        if t in FOLLOW and t in ut:
            usp = re.search(r"script-path=([^,]+)", ut[t])
            csp = re.search(r"script-path=([^,]+)", l)
            if usp and csp and usp.group(1).strip() != csp.group(1).strip():
                l = re.sub(r"script-path=[^,]+", "script-path=" + usp.group(1).strip(), l)
                changed.append(t)
        out.append(l)
    if changed:
        open(TASKS, "w", encoding="utf-8").write("\n".join(out) + "\n")
    mine = {tag_of(l) for l in out if "cron " in l}
    cand = [l.strip() for t, l in ut.items() if t not in mine and ("签到" in t or "sign" in t.lower())]
    open(CAND, "w", encoding="utf-8").write("# upstream candidate sign-in tasks (auto; review before use)\n" + "\n".join(cand) + "\n")
    log = "%s synced. changed=%s candidates=%d\n" % (datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), changed or "none", len(cand))
    open(LOG, "a", encoding="utf-8").write(log)
    print(log)


if __name__ == "__main__":
    main()