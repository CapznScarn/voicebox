---
name: clipping-pipeline
description: Turn a long video (YouTube or Twitch URL, or a local file) into 9:16 vertical clips and queue them for YouTube Shorts, Instagram Reels, TikTok and X. Uses yt-dlp to download, ClipsAI to find and reframe clips, and Postiz to schedule. Use when the user asks to clip a stream, podcast, interview or VOD, make shorts or reels from a long video, or schedule clips.
---

# Clipping pipeline

yt-dlp -> ClipsAI -> Postiz. Best for speech (podcasts, interviews, talks): ClipsAI finds clips from the transcript.

## Setup (once per machine)

```bash
.claude/skills/clipping-pipeline/scripts/setup.sh                 # yt-dlp, ClipsAI, Postiz source
.claude/skills/clipping-pipeline/scripts/setup.sh --with-postiz   # also start Postiz in Docker on localhost:4007
```

Everything goes in `~/clipping-pipeline` (override with `CLIPPING_HOME`). Needs `git`, `uv`, `ffmpeg`, `unzip`, `curl` and libmagic. Models download on first use.

## Workflow

```bash
PY=~/clipping-pipeline/.venv/bin/python
CLI=.claude/skills/clipping-pipeline/scripts/pipeline.py
```

1. **Download:** `$PY $CLI fetch "<url>"` prints the file path. Only use videos the user owns or may reuse; ask if unclear.
2. **Find clips:** `$PY $CLI find <video>` writes `clips.json` beside the video. Options: `--model small`, `--lang ur`, `--min-seconds 15`, `--max-seconds 60`, `--max-clips 5`.
3. **Choose:** ClipsAI splits by topic and gives no score, and `suggested` only goes by length. Read each candidate's `text` and pick the ones with a strong opening and a complete thought.
   Fix `start`/`end` in `clips.json` so each clip opens on the hook and ends on the payoff.
   Then write a short `hook` for each picked clip in `clips.json` (one line, emoji allowed); it goes in the white box at the top.
4. **Render:** `$PY $CLI render <clips.json> --pick 2,5,7` writes 1080x1920 files with word-by-word captions. `--layout fit` shows the whole shot over a blurred background (or set `"layout": "fit"` on one clip); `--no-captions` skips captions and hook. Check a frame of each before moving on.
   Rendering also saves each clip's caption `words` (times in clip seconds). Read them, fix misheard words and names, and render again. Delete `words` and `plan` if you change `start` or `end`.
   Rendering saves each clip's `plan`: shots as `[start, end, x, y]` in clip seconds, `x`/`y` being the crop's top left corner in source pixels. If a shot misses its subject, change `x`, or set it to `null` to show the whole shot over a blurred background, then render again (fast, the plan is reused).
5. **Write copy:** fill in `title` and `caption` for each entry under `rendered` in `clips.json`.
6. **Queue:** `$PY $CLI channels` lists channel ids, then
   `$PY $CLI post <clips.json> --channels <id>,<id> --start 2027-01-05T18:00 --every-hours 24`.
   Give `--start` a UTC offset (`...T18:00+05:00`) when the machine is not in the user's time zone, as in cloud sessions.
   This creates **drafts**. Add `--schedule` only after the user has approved the clips, copy, channels and times, because those posts go public.

`$PY $CLI run <url-or-file>` does steps 1, 2 and 4 with the suggested clips.

## Environment variables

| Variable | Needed for |
| --- | --- |
| `POSTIZ_API_KEY` | `channels` and `post`. From Postiz: Settings > Public API. |
| `POSTIZ_API_URL` | Default `http://localhost:4007/api/public/v1`. Postiz cloud: `https://api.postiz.com/public/v1`. |
| `HF_TOKEN` | Optional. Crops follow whoever is speaking; accept the terms of `pyannote/speaker-diarization-3.1` and `pyannote/segmentation-3.0` on Hugging Face first. Without it, crops follow faces in each scene. |

Never commit these or write them into `clips.json`.

## Limits

- Each social network must be connected in the Postiz dashboard first. Self-hosted Postiz needs the user's own developer app keys per network, and Instagram and TikTok need media at a public HTTPS URL.
- Cloud sessions with limited network cannot download from YouTube until `*.googlevideo.com` is allowed in the environment settings (Twitch also needs `*.twitch.tv`, `*.ttvnw.net` and `*.cloudfront.net`). A local file always works.
- On a CPU, transcription and face detection are slow for long videos; use `--model tiny` or `base` for a quick pass.
