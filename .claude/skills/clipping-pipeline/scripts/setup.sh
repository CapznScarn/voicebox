#!/usr/bin/env bash
# Installs yt-dlp, ClipsAI and Postiz into $CLIPPING_HOME (default ~/clipping-pipeline).
# Usage: setup.sh [--with-postiz]   (--with-postiz also starts Postiz in Docker)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${CLIPPING_HOME:-$HOME/clipping-pipeline}"
# Commits this skill was tested with.
YTDLP_REF="${YTDLP_REF:-525b8ebc637f3b8c85172755d6a606bd741b4080}"
CLIPSAI_REF="${CLIPSAI_REF:-8e73c8adc112c745b84ec240f11a91457bfd3141}"
POSTIZ_REF="${POSTIZ_REF:-0a7d52974fb0db8b93121178f4363b90e9fe3b80}"

for tool in git uv ffmpeg ffprobe curl unzip; do
  command -v "$tool" >/dev/null || { echo "Missing: $tool. Install it first." >&2; exit 1; }
done
if [ "$(uname)" = Linux ] && ! ldconfig -p | grep libmagic >/dev/null; then
  echo "Missing: libmagic (apt install libmagic1)." >&2; exit 1
fi

fetch() { # url ref dir
  [ -d "$3/.git" ] || git init -q "$3"
  if [ "$(git -C "$3" rev-parse -q --verify HEAD || true)" != "$2" ]; then
    git -C "$3" fetch -q --depth 1 "$1" "$2"
    git -C "$3" checkout -q FETCH_HEAD
  fi
}

mkdir -p "$ROOT"
fetch https://github.com/yt-dlp/yt-dlp.git "$YTDLP_REF" "$ROOT/yt-dlp" &
fetch https://github.com/ClipsAI/clipsai.git "$CLIPSAI_REF" "$ROOT/clipsai" &
fetch https://github.com/gitroomhq/postiz-app.git "$POSTIZ_REF" "$ROOT/postiz-app" &
for job in $(jobs -p); do wait "$job"; done

[ -x "$ROOT/.venv/bin/python" ] || uv venv -q --python 3.11 "$ROOT/.venv"
uv pip install -q --python "$ROOT/.venv/bin/python" --overrides "$HERE/overrides.txt" \
  "$ROOT/yt-dlp[default]" "$ROOT/clipsai" \
  'whisperx==3.4.5' 'pyannote.audio==3.4.0' 'mediapipe==0.10.21' \
  'torch==2.8.0' 'setuptools<81' requests

# Sentence tokenizer used by ClipsAI.
NLTK_DIR="$ROOT/.venv/nltk_data/tokenizers"
if [ ! -d "$NLTK_DIR/punkt_tab" ]; then
  mkdir -p "$NLTK_DIR"
  curl -fsSL -o "$NLTK_DIR/punkt_tab.zip" \
    https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt_tab.zip
  unzip -qo "$NLTK_DIR/punkt_tab.zip" -d "$NLTK_DIR"
fi

if [ "${1:-}" = "--with-postiz" ]; then
  docker info >/dev/null 2>&1 || { echo "Docker is not running; Postiz was not started." >&2; exit 1; }
  cd "$ROOT/postiz-app"
  [ -f .env ] || (umask 077; echo "JWT_SECRET=$(python3 -c 'import secrets; print(secrets.token_hex(32))')" > .env)
  # Own secret instead of the published placeholder, and localhost only.
  cat > docker-compose.override.yaml <<'YAML'
services:
  postiz:
    environment:
      JWT_SECRET: ${JWT_SECRET:?}
    ports: !override
      - '127.0.0.1:4007:5000'
YAML
  docker compose up -d postiz temporal
  echo "Postiz is starting on http://localhost:4007 (allow a minute or two)."
fi
echo "Installed in $ROOT"
