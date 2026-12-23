#!/usr/bin/env python3
"""Read, analyse and post to one Instagram professional account.

  me                                 account name, followers, number of posts
  report [--limit 50]                rank posts against the account's own median
  post --video-url URL --caption T   check a reel; add --publish to make it public

Uses only the standard library and the Instagram API with Unified Login
(graph.facebook.com and a system user token). Set IG_USER_ID to the account's numeric id.
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

METRICS = ["views", "reach", "likes", "comments", "shares", "saved"]
REEL_METRICS = ["ig_reels_avg_watch_time"]
MIN_POSTS = 10  # below this, a ranking is mostly noise
MIN_AGE_HOURS = 48  # Instagram's numbers can lag this much


class ApiError(Exception):
    pass


class PublishUnknown(Exception):
    """The publish request failed, but the reel may be live. Never retry blindly."""


def call(method, path, **params):
    base = os.environ.get("IG_API_URL", "https://graph.facebook.com").rstrip("/")
    # In a cloud session the proxy replaces this placeholder with the saved network secret.
    token = os.environ.get("IG_ACCESS_TOKEN", "placeholder")
    data = urllib.parse.urlencode(params)
    url = f"{base}/{path}" + (f"?{data}" if method == "GET" and data else "")
    req = urllib.request.Request(url, method=method, data=data.encode() if method == "POST" else None,
                                 headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            body = json.loads(body)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        raise ApiError(f"{method} {path.split('?')[0]}: {e.code} {body[:400]}") from None
    except urllib.error.URLError as e:
        raise ApiError(f"{method} {path}: {e.reason}") from None


def user_id():
    # "me" is the system user here, not the Instagram account.
    value = os.environ.get("IG_USER_ID", "").strip()
    if not value.isdigit():
        raise ApiError("Set IG_USER_ID to the Instagram account's numeric id (Business settings > Instagram accounts).")
    return value


def account():
    return call("GET", user_id(), fields="id,username,followers_count,media_count")


def list_media(limit):
    fields = "id,caption,media_type,media_product_type,permalink,timestamp"
    items, after = [], None
    while len(items) < limit:
        page = call("GET", f"{user_id()}/media", fields=fields, limit=min(50, limit - len(items)),
                    **({"after": after} if after else {}))
        items += page.get("data", [])
        paging = page.get("paging", {})
        after = paging.get("cursors", {}).get("after")
        if not page.get("data") or not after or "next" not in paging:
            break
    return items[:limit]


def insights(media):
    names = METRICS + (REEL_METRICS if media.get("media_product_type") == "REELS" else [])
    try:
        rows = call("GET", f"{media['id']}/insights", metric=",".join(names))["data"]
    except ApiError as e:
        # Expected for posts made before the account became professional.
        print(f"No insights for {media.get('permalink', media['id'])}: {e}", file=sys.stderr)
        return None
    out = {}
    for row in rows:
        values = row.get("values") or [row.get("total_value", {})]
        if values and values[0].get("value") is not None:
            out[row["name"]] = values[0]["value"]
    return out


def build_rows(media, now):
    rows = []
    for m in media:
        stats = insights(m)
        if stats is None:
            continue
        posted = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        views = stats.get("views")
        reach = stats.get("reach")
        deep = [stats[k] for k in ("shares", "saved") if k in stats]
        watch = stats.get("ig_reels_avg_watch_time")
        rows.append({
            "id": m["id"], "posted_utc": posted.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M"),
            "age_hours": round((now - posted).total_seconds() / 3600, 1),
            "title": " ".join((m.get("caption") or "(no caption)").split())[:60],
            "link": m.get("permalink", ""),
            **{k: stats.get(k) for k in METRICS},
            "avg_watch_seconds": round(watch / 1000, 1) if watch is not None else None,
            "share_save_rate": round(100 * sum(deep) / reach, 2) if deep and reach else None,
            "views_x_median": None, "verdict": "no data" if views is None else "too new",
        })
    settled = [r for r in rows if r["age_hours"] >= MIN_AGE_HOURS and r["views"] is not None]
    mid = median(r["views"] for r in settled) if settled else 0
    for r in settled:
        if mid:
            r["views_x_median"] = round(r["views"] / mid, 2)
        if len(settled) < MIN_POSTS or not mid:
            r["verdict"] = "need more posts"
        else:
            r["verdict"] = ("worked" if r["views_x_median"] >= 1.5
                            else "weak" if r["views_x_median"] <= 0.5 else "average")
    rows.sort(key=lambda r: (r["views"] is not None, r["views"] or 0), reverse=True)
    return rows, len(settled)


def report(args):
    now = datetime.now(timezone.utc)
    me = account()
    rows, settled = build_rows(list_media(args.limit), now)
    print(f"@{me.get('username')}  followers: {me.get('followers_count')}  posts: {me.get('media_count')}")
    if not rows:
        print("No posts with insights yet.")
        return
    cols = ["verdict", "views", "views_x_median", "reach", "avg_watch_seconds",
            "share_save_rate", "likes", "comments", "posted_utc", "title"]
    print("| " + " | ".join(cols) + " |\n|" + " --- |" * len(cols))
    for r in rows:
        print("| " + " | ".join("-" if r[c] is None else str(r[c]).replace("|", "/") for c in cols) + " |")
    if settled < MIN_POSTS:
        print(f"\nOnly {settled} posts are older than {MIN_AGE_HOURS}h; {MIN_POSTS} are needed for verdicts.")
    args.out.mkdir(parents=True, exist_ok=True)
    out = args.out / f"report-{now:%Y%m%d-%H%M%S}.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved: {out}")


def publish_reel(video_url, caption, wait=10, max_checks=60):
    """Publish and return the media id. ApiError means nothing went live."""
    box = call("POST", f"{user_id()}/media", media_type="REELS", video_url=video_url, caption=caption)["id"]
    for _ in range(max_checks):
        state = call("GET", box, fields="status_code,status")
        if state["status_code"] == "FINISHED":
            break
        if state["status_code"] in ("ERROR", "EXPIRED"):
            raise ApiError(f"Instagram could not process the video: {state.get('status')}")
        time.sleep(wait)
    else:
        raise ApiError("Instagram is still processing the video; nothing was published.")
    try:
        return call("POST", f"{user_id()}/media_publish", creation_id=box)["id"]
    except Exception as e:
        raise PublishUnknown(str(e)) from e


def post(args):
    if urllib.parse.urlparse(args.video_url).scheme != "https":
        sys.exit("--video-url must be a public https link.")
    if len(args.caption) > 2200:
        sys.exit("Caption is over Instagram's 2200 characters.")
    me = account()
    print(f"Account: @{me['username']}\nVideo: {args.video_url}\nCaption: {args.caption}")
    if not args.publish:
        print("\nNothing was posted. Add --publish once the owner has approved this.")
        return
    try:
        print("Published, media id", publish_reel(args.video_url, args.caption, args.wait, args.max_checks))
    except PublishUnknown as e:
        sys.exit(f"{e}\nCheck the account before trying again: the reel may already be live.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("me")
    r = sub.add_parser("report")
    r.add_argument("--limit", type=int, default=50)
    r.add_argument("--out", type=Path, default=Path.home() / "instagram-data")
    c = sub.add_parser("post")
    c.add_argument("--video-url", required=True)
    c.add_argument("--caption", required=True)
    c.add_argument("--publish", action="store_true", help="really post; without it nothing is sent")
    c.add_argument("--wait", type=float, default=10, help="seconds between processing checks")
    c.add_argument("--max-checks", type=int, default=60)
    args = p.parse_args()
    try:
        if args.cmd == "me":
            print(json.dumps(account(), indent=2, ensure_ascii=False))
        else:
            {"report": report, "post": post}[args.cmd](args)
    except ApiError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
