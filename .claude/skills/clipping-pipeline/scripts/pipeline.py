#!/usr/bin/env python3
"""yt-dlp -> ClipsAI -> Postiz.

  fetch   URL                 download a video            -> source.mp4
  find    VIDEO               transcribe, detect clips    -> clips.json
  render  CLIPS_JSON          cut and reframe to 9:16     -> clip_XX.mp4
  post    CLIPS_JSON          upload and queue in Postiz (drafts by default)
  channels                    list the channels connected in Postiz
  run     URL_OR_FILE         fetch + find + render
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ.setdefault("NLTK_DATA", str(Path(sys.prefix) / "nltk_data"))


CAPTION_MODEL = "mobiuslabsgmbh/faster-whisper-large-v3-turbo"
_caption_model = None


def fetch(url, workdir):
    workdir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-m", "yt_dlp", "--no-playlist",
        "-f", "bv*[height<=1080]+ba/b[height<=1080]/b",
        "--merge-output-format", "mp4", "--remux-video", "mp4",
        "-o", str(workdir / "source.%(ext)s"),
        "--print", "after_move:filepath", "--no-simulate",
    ]
    if shutil.which("node"):  # YouTube needs a JS runtime; yt-dlp only looks for deno by default
        cmd += ["--js-runtimes", "node"]
    cmd += ["--", url]
    out = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, text=True).stdout
    return Path(out.strip().splitlines()[-1])


def allow_bundled_vad():
    """Let torch's safe loader accept the config types in WhisperX's VAD checkpoint."""
    import collections
    import typing

    import omegaconf
    import torch
    from pyannote.audio.core import model, task

    torch.serialization.add_safe_globals([
        omegaconf.listconfig.ListConfig, omegaconf.dictconfig.DictConfig,
        omegaconf.base.ContainerMetadata, omegaconf.base.Metadata,
        omegaconf.nodes.AnyNode, typing.Any, collections.defaultdict,
        list, dict, int, torch.torch_version.TorchVersion,
        model.Introspection, task.Specifications, task.Problem, task.Resolution,
    ])


def suggest(clips, limit, target=40):
    """Non-overlapping clips nearest the target length. ClipsAI itself gives no score."""
    chosen = []
    for clip in sorted(clips, key=lambda c: abs(c["duration"] - target)):
        if len(chosen) == limit:
            break
        if all(clip["end"] <= c["start"] or clip["start"] >= c["end"] for c in chosen):
            chosen.append(clip)
    return sorted(c["id"] for c in chosen)


def find(video, args, outdir=None):
    if args.min_seconds >= args.max_seconds:
        sys.exit("--min-seconds must be below --max-seconds.")
    allow_bundled_vad()
    from clipsai import ClipFinder, Transcriber

    # Same Meta model family as the default, but from Hugging Face like the other models.
    from whisperx import alignment

    alignment.DEFAULT_ALIGN_MODELS_TORCH.pop("en", None)
    alignment.DEFAULT_ALIGN_MODELS_HF["en"] = "facebook/wav2vec2-base-960h"

    video = Path(video).resolve()
    transcript = Transcriber(model_size=args.model).transcribe(
        audio_file_path=str(video), iso6391_lang_code=args.lang
    )
    found = ClipFinder(
        min_clip_duration=args.min_seconds, max_clip_duration=args.max_seconds
    ).find_clips(transcription=transcript)

    clips = [
        {
            "id": n,
            "start": round(clip.start_time, 3),
            "end": round(clip.end_time, 3),
            "duration": round(clip.end_time - clip.start_time, 3),
            "text": transcript.text[clip.start_char:clip.end_char].strip(),
            "hook": "",
        }
        for n, clip in enumerate(sorted(found, key=lambda c: (c.start_time, c.end_time)), 1)
    ]
    manifest = {
        "source": str(video),
        "language": transcript.language,
        "suggested": suggest(clips, args.max_clips),
        "clips": clips,
        "rendered": [],
    }
    path = (outdir or video.parent) / "clips.json"
    save(path, manifest)
    print(f"{len(clips)} candidate(s), suggested {manifest['suggested']} -> {path}")
    if not clips:
        print("Nothing matched. Try a longer video or a wider --min/--max-seconds range.")
    return path


def save(path, manifest):
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def detect_scenes(media, min_scene_duration=0.25):
    """ClipsAI passes a float frame count, which current scenedetect reads as seconds."""
    from scenedetect import AdaptiveDetector, detect

    frames = max(1, round(min_scene_duration * media.get_frame_rate()))
    scenes = detect(media.path, AdaptiveDetector(min_scene_len=frames))
    return [round(scene[1].get_seconds(), 6) for scene in scenes[:-1]]


def crop_plan(clip_path, hf_token):
    """9:16 crop per shot from ClipsAI: follows speakers with a token, faces per scene without.

    Shots without a face get no crop, so they are shown whole.
    """
    from clipsai.diarize.pyannote import PyannoteDiarizer
    from clipsai.media.audiovideo_file import AudioVideoFile
    from clipsai.resize.resizer import Resizer

    faceless = []

    class TrackingResizer(Resizer):
        def _find_first_sec_with_face_for_each_segment(self, *args, **kwargs):
            segments = super()._find_first_sec_with_face_for_each_segment(*args, **kwargs)
            faceless.extend((s["start_time"], s["end_time"]) for s in segments if not s["found_face"])
            return segments

    media = AudioVideoFile(str(clip_path))
    if hf_token:
        speakers = PyannoteDiarizer(auth_token=hf_token).diarize(media)
    else:
        speakers = [{"speakers": [0], "start_time": 0.0, "end_time": media.get_duration()}]
    resizer = TrackingResizer()
    crops = resizer.resize(media, speakers, detect_scenes(media), aspect_ratio=(9, 16))
    resizer.cleanup()
    shots = []
    for seg in crops.segments:
        middle = (seg.start_time + seg.end_time) / 2
        blank = any(a <= middle <= b for a, b in faceless)
        shots.append([seg.start_time, seg.end_time, None if blank else seg.x, None if blank else seg.y])
    return shots, [crops.crop_width, crops.crop_height]


def caption_words(media, language):
    """Word times for one clip, straight from Whisper.

    WhisperX's voice filter drops speech in noisy scenes and shifts the words around the gap,
    which is fine for finding clips but not for captions.
    """
    global _caption_model
    from faster_whisper import WhisperModel

    if _caption_model is None:
        _caption_model = WhisperModel(CAPTION_MODEL, device="auto", compute_type="int8")
    segments, _ = _caption_model.transcribe(
        str(media), language=language, word_timestamps=True, vad_filter=False,
        condition_on_previous_text=False)
    return [{"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)}
            for seg in segments for w in seg.words]


def render_clip(source, clip, out, hf_token, language, layout, with_captions):
    cut = out.with_suffix(".cut.mp4")
    extras = []
    clip["duration"] = round(clip["end"] - clip["start"], 3)
    try:
        ffmpeg("-ss", clip["start"], "-t", clip["duration"], "-i", source,
               "-map", "0:v:0", "-map", "0:a:0", "-c:v", "libx264", "-crf", 16,
               "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", cut)
        if clip.get("plan", {}).get("range") != [clip["start"], clip["end"]]:
            shots = [[0, clip["duration"], None, None]]
            size = None
            if layout != "fit":
                shots, size = crop_plan(cut, hf_token)
            clip["plan"] = {"range": [clip["start"], clip["end"]], "size": size, "shots": shots}
        shots, size = clip["plan"]["shots"], clip["plan"]["size"]
        n = len(shots)
        parts = ["[0:v]split=%d%s" % (n, "".join(f"[s{i}]" for i in range(n)))]
        for i, (start, end, x, y) in enumerate(shots):
            # Open-ended first and last parts, so no frame is lost at the edges.
            trim = ([f"start={start}"] if i else []) + ([f"end={end}"] if i < n - 1 else [])
            head = f"[s{i}]trim={':'.join(trim) or 'start=0'},setpts=PTS-STARTPTS"
            if x is None:  # whole shot over a blurred copy of itself
                parts += [
                    f"{head},split[a{i}][b{i}]",
                    f"[a{i}]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
                    f"gblur=sigma=12,scale=1080:1920,setsar=1[bg{i}]",
                    f"[b{i}]crop='min(iw,ih*4/3)':ih,scale=1080:-2,setsar=1[fg{i}]",
                    f"[bg{i}][fg{i}]overlay=0:(H-h)/2,format=yuv420p[v{i}]",
                ]
            else:
                parts.append(f"{head},crop={size[0]}:{size[1]}:{x}:{y},"
                             f"scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p[v{i}]")
        parts.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]")
        inputs, last = ["-i", cut], "v"
        if with_captions:
            import captions

            fonts = Path(sys.prefix) / "fonts"
            if clip.get("words") is None:
                clip["words"] = caption_words(cut, language)
            ass = out.with_suffix(".ass")
            extras.append(ass)
            ass.write_text(captions.ass(clip["words"], 0, clip["duration"]))
            parts.append(f"[{last}]ass=filename='{ass}':fontsdir='{fonts}'[c]")
            last = "c"
            if clip.get("hook"):
                png = out.with_suffix(".hook.png")
                extras.append(png)
                captions.hook_image(clip["hook"], fonts, png)
                inputs += ["-i", png]
                parts.append(f"[{last}][1:v]overlay=(W-w)/2:107[h]")
                last = "h"
        # The audio is kept whole, so crop changes cannot click or drift.
        ffmpeg(*inputs, "-filter_complex", ";".join(parts), "-map", f"[{last}]", "-map", "0:a",
               "-c:v", "libx264", "-crf", 19, "-preset", "medium", "-pix_fmt", "yuv420p",
               "-c:a", "copy", "-movflags", "+faststart", out)
    finally:
        for tmp in [cut, *extras]:
            tmp.unlink(missing_ok=True)


def render(path, ids=None, captions=True, layout="crop"):
    path = Path(path).resolve()
    manifest = json.loads(path.read_text())
    by_id = {c["id"]: c for c in manifest["clips"]}
    ids = ids or manifest["suggested"]
    unknown = [i for i in ids if i not in by_id]
    if unknown:
        sys.exit(f"No such clip id: {unknown}")
    allow_bundled_vad()
    manifest["rendered"] = [r for r in manifest["rendered"] if r["id"] not in ids]
    for i in ids:
        out = path.parent / f"clip_{i:02d}.mp4"
        render_clip(manifest["source"], by_id[i], out, os.environ.get("HF_TOKEN"),
                    manifest["language"], by_id[i].get("layout", layout), captions)
        # Fill in title and caption before `post`.
        manifest["rendered"].append({"id": i, "file": str(out), "title": "", "caption": ""})
        save(path, manifest)
        print(out)


class Postiz:
    def __init__(self):
        import requests

        key = os.environ.get("POSTIZ_API_KEY")
        if not key:
            sys.exit("Set POSTIZ_API_KEY (Postiz > Settings > Public API).")
        self.base = os.environ.get("POSTIZ_API_URL", "http://localhost:4007/api/public/v1").rstrip("/")
        self.http = requests.Session()
        self.http.headers["Authorization"] = key

    def call(self, method, route, **kwargs):
        r = self.http.request(method, self.base + route, timeout=600, **kwargs)
        if not r.ok:
            sys.exit(f"Postiz {method} {route} failed: {r.status_code} {r.text[:500]}")
        return r.json()

    def channels(self):
        return self.call("GET", "/integrations")

    def upload(self, file):
        with open(file, "rb") as fh:
            return self.call("POST", "/upload", files={"file": (Path(file).name, fh, "video/mp4")})


def settings_for(provider, title, privacy):
    public = privacy == "public"
    if provider == "youtube":
        return {"title": title[:100], "type": privacy, "selfDeclaredMadeForKids": "no", "tags": []}
    if provider in ("tiktok", "tiktok-business"):
        return {
            "title": title[:90], "privacy_level": "PUBLIC_TO_EVERYONE" if public else "SELF_ONLY",
            "duet": False, "stitch": False, "comment": True, "autoAddMusic": "no",
            "brand_content_toggle": False, "brand_organic_toggle": False,
            "content_posting_method": "DIRECT_POST",
        }
    if provider in ("instagram", "instagram-standalone"):
        return {"post_type": "post"}
    if provider == "x":
        return {"who_can_reply_post": "everyone"}
    sys.exit(f"Channel type '{provider}' is not set up here. Supported: youtube, tiktok, instagram, x.")


def post(path, args):
    manifest = json.loads(Path(path).read_text())
    rendered = manifest["rendered"]
    if not rendered:
        sys.exit("Nothing rendered yet. Run `render` first.")
    if any(not c["title"] for c in rendered):
        sys.exit('Fill in "title" (and "caption") for each entry under "rendered" in clips.json first.')
    when = datetime.fromisoformat(args.start) if args.start else datetime.now().astimezone() + timedelta(hours=1)
    if when.tzinfo is None:
        when = when.astimezone()
    if args.schedule and when <= datetime.now(timezone.utc):
        sys.exit("--start is in the past.")

    api = Postiz()
    connected = {c["id"]: c for c in api.channels() if not c.get("disabled")}
    missing = [c for c in args.channels if c not in connected]
    if missing:
        sys.exit(f"Not connected in Postiz: {missing}. Run `channels` to list ids.")
    plans = [
        [{"integration": {"id": c},
          "settings": {"__type": connected[c]["identifier"],
                       **settings_for(connected[c]["identifier"], clip["title"], args.privacy)}}
         for c in args.channels]
        for clip in rendered
    ]
    for n, (clip, posts) in enumerate(zip(rendered, plans)):
        if clip.get("posted"):
            print(f"clip {clip['id']}: already sent, skipped")
            continue
        media = api.upload(clip["file"])
        slot = when + timedelta(hours=args.every_hours * n)
        for p in posts:
            p["value"] = [{"content": clip["caption"] or clip["title"],
                           "image": [{"id": media["id"], "path": media["path"]}]}]
        api.call("POST", "/posts", json={
            "type": "schedule" if args.schedule else "draft",
            "shortLink": False, "tags": [],
            "date": slot.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
            "posts": posts,
        })
        clip["posted"] = slot.isoformat()
        save(Path(path), manifest)
        print(f"clip {clip['id']}: {'scheduled' if args.schedule else 'draft'} for {slot:%Y-%m-%d %H:%M %Z}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    root = Path(os.environ.get("CLIPPING_HOME", Path.home() / "clipping-pipeline"))

    def cmd(name, target=None):
        p = sub.add_parser(name)
        if target:
            p.add_argument(target)
        return p

    def find_options(p):
        p.add_argument("--model", default="small", help="Whisper model: tiny, base, small, medium, large-v2")
        p.add_argument("--lang", help="ISO code such as en, ur, hi (default: detect)")
        p.add_argument("--min-seconds", type=int, default=15)
        p.add_argument("--max-seconds", type=int, default=60)
        p.add_argument("--max-clips", type=int, default=5)

    default_dir = root / "output" / datetime.now().strftime("%Y%m%d-%H%M%S")
    cmd("fetch", "url").add_argument("--dir", type=Path, default=default_dir)
    find_options(cmd("find", "video"))
    p = cmd("render", "manifest")
    p.add_argument("--pick", type=lambda s: [int(x) for x in s.split(",")],
                   help="clip ids, e.g. 2,5,7 (default: suggested)")
    p.add_argument("--no-captions", action="store_true", help="skip captions and hook box")
    p.add_argument("--layout", choices=["crop", "fit"], default="crop",
                   help="crop: fill the frame, following faces; fit: whole shot over a blurred background")
    cmd("channels")
    p = cmd("post", "manifest")
    p.add_argument("--channels", required=True, type=lambda s: s.split(","), help="Postiz channel ids")
    p.add_argument("--schedule", action="store_true", help="really schedule; without it only drafts are made")
    p.add_argument("--start", help="first slot, e.g. 2027-01-05T18:00 (default: in one hour)")
    p.add_argument("--every-hours", type=float, default=24)
    p.add_argument("--privacy", choices=["public", "private"], default="public")
    p = cmd("run", "source")
    p.add_argument("--dir", type=Path, default=default_dir)
    find_options(p)
    args = ap.parse_args()

    if args.cmd == "fetch":
        print(fetch(args.url, args.dir))
    elif args.cmd == "find":
        find(args.video, args)
    elif args.cmd == "render":
        render(args.manifest, args.pick, not args.no_captions, args.layout)
    elif args.cmd == "channels":
        for c in Postiz().channels():
            print(c["id"], c["identifier"], c["name"], "(disabled)" if c.get("disabled") else "")
    elif args.cmd == "post":
        post(args.manifest, args)
    else:
        local = Path(args.source)
        if local.is_file():
            args.dir.mkdir(parents=True, exist_ok=True)
            video = local
        else:
            video = fetch(args.source, args.dir)
        render(find(video, args, args.dir))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(f"{Path(str(e.cmd[0])).name} failed with exit code {e.returncode}.")
