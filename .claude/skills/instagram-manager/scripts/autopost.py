#!/usr/bin/env python3
"""Post approved reels from a queue when their time comes. Runs in GitHub Actions.

  init DIR                               set up a queue repository in DIR
  add VIDEO --caption T --at TIME        queue a reel (TIME needs a UTC offset)
  approve ID / list
  claim                                  mark the next due reel as "publishing"
  publish                                publish the claimed reel

claim and publish are separate so the claim can be pushed first: if a run dies
halfway, the reel stays claimed and is never posted twice.
"""
import argparse
import json
import os
import re
import shutil
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import insta

MIN_GAP = timedelta(hours=4)  # after a delay, do not post a backlog all at once
HERE = Path(__file__).resolve().parent


def load():
    path = Path("queue.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def save(items):
    tmp = Path("queue.json.tmp")
    tmp.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace("queue.json")


def parse_time(text):
    when = datetime.fromisoformat(text)
    if when.tzinfo is None:
        raise ValueError(f"{text}: add a UTC offset, e.g. 2027-01-05T20:00+05:00")
    return when


def now():
    return datetime.now(timezone.utc)


def output(name, value):
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"{name}={value}\n")


def init(args):
    args.dir.mkdir(parents=True, exist_ok=True)
    (args.dir / "videos").mkdir(exist_ok=True)
    (args.dir / "videos" / ".gitkeep").touch()
    (args.dir / "scripts").mkdir(exist_ok=True)
    for name in ("insta.py", "autopost.py"):
        shutil.copy(HERE / name, args.dir / "scripts" / name)
    flow = args.dir / ".github" / "workflows"
    flow.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE.parent / "autopost.yml", flow / "autopost.yml")
    if not (args.dir / "queue.json").exists():
        (args.dir / "queue.json").write_text("[]\n")


def add(args):
    if args.video.suffix.lower() not in (".mp4", ".mov"):
        sys.exit("Instagram needs an mp4 or mov.")
    if args.video.stat().st_size > 95 * 1024 * 1024:
        sys.exit("The video is over 95 MB; GitHub refuses files over 100 MB.")
    if len(args.caption) > 2200:
        sys.exit("Caption is over Instagram's 2200 characters.")
    when = parse_time(args.at)
    items = load()
    slug = re.sub(r"[^a-z0-9]+", "-", args.video.stem.lower()).strip("-") or "reel"
    item_id = f"{when.astimezone(timezone.utc):%Y%m%d-%H%M}-{slug}"
    if any(i["id"] == item_id for i in items):
        sys.exit(f"{item_id} is already queued.")
    target = Path("videos") / (item_id + args.video.suffix.lower())
    target.parent.mkdir(exist_ok=True)
    shutil.copy(args.video, target)
    items.append({"id": item_id, "video": target.as_posix(), "caption": args.caption,
                  "publish_at": when.isoformat(), "status": "waiting_approval"})
    save(sorted(items, key=lambda i: parse_time(i["publish_at"])))
    print("Queued", item_id, "(not approved yet)")


def approve(args):
    items = load()
    item = next((i for i in items if i["id"] == args.id), None)
    if not item or item["status"] not in ("waiting_approval", "failed"):
        sys.exit(f"Nothing to approve: {args.id} is {item['status'] if item else 'not in the queue'}.")
    item["status"] = "approved"
    item.pop("error", None)
    save(items)
    print("Approved", args.id, "for", item["publish_at"])


def show(_):
    for i in load():
        print(i["status"].ljust(17), i["publish_at"], i["id"], i.get("error", ""))


def claim(_):
    items = load()
    if any(i["status"] == "publishing" for i in items):
        sys.exit("A reel is stuck in 'publishing'. Check Instagram, then set it to 'posted' or 'approved' by hand.")
    last = max((parse_time(i["finished_at"]) for i in items if i["status"] in ("posted", "unknown")), default=None)
    due = [i for i in items if i["status"] == "approved" and parse_time(i["publish_at"]) <= now()]
    if not due or (last and now() - last < MIN_GAP):
        print("Nothing to post now.")
        output("claimed", "false")
        return
    item = min(due, key=lambda i: parse_time(i["publish_at"]))
    item["status"] = "publishing"
    save(items)
    print("Claimed", item["id"])
    output("claimed", "true")


def public_url(path):
    """A link Instagram can fetch. For a private repository GitHub signs a short-lived one."""
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    url = f"{api}/repos/{os.environ['GITHUB_REPOSITORY']}/contents/{urllib.parse.quote(path)}"
    ref = urllib.parse.quote(os.environ.get("GITHUB_REF_NAME", "main"), safe="")
    req = urllib.request.Request(f"{url}?ref={ref}", headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github.object+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["download_url"]


def publish(args):
    items = load()
    item = next((i for i in items if i["status"] == "publishing"), None)
    if not item:
        sys.exit("Nothing is claimed.")
    try:
        item["media_id"] = insta.publish_reel(public_url(item["video"]), item["caption"], args.wait)
        item["status"] = "posted"
    except insta.PublishUnknown as e:
        item.update(status="unknown", error=str(e)[:300])
    except Exception as e:  # nothing went live; approve again to retry
        item.update(status="failed", error=str(e)[:300])
    item["finished_at"] = now().isoformat(timespec="seconds")
    save(items)
    print(item["status"], item["id"], item.get("error", ""))
    if item["status"] != "posted":
        sys.exit(1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("init"); c.add_argument("dir", type=Path); c.set_defaults(run=init)
    c = sub.add_parser("add"); c.add_argument("video", type=Path); c.set_defaults(run=add)
    c.add_argument("--caption", required=True); c.add_argument("--at", required=True)
    c = sub.add_parser("approve"); c.add_argument("id"); c.set_defaults(run=approve)
    sub.add_parser("list").set_defaults(run=show)
    sub.add_parser("claim").set_defaults(run=claim)
    c = sub.add_parser("publish"); c.add_argument("--wait", type=float, default=10); c.set_defaults(run=publish)
    args = p.parse_args()
    try:
        args.run(args)
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
