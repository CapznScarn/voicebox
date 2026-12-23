# Reel Studio Kit - Claude Code Instructions

## Goal
Is folder mein vertical short-form reels (Instagram / YouTube Shorts) banane
hain. Final output hamesha MP4 hota hai: 1080x1920 (9:16), 30 fps, H.264,
yuv420p, AAC audio. User Hinglish mein baat karta hai - usi language mein
reply do. Reply chhote aur seedhe rakho.

## Folder structure
reel-studio-kit/
  CLAUDE.md       <- yeh file
  assets/         logos, icons, photos (user yahan files rakhega)
  voiceover/      voiceover mp3/wav (jaise ElevenLabs se)
  scripts/        render scripts (Python) - tum yahan likhoge
  frames/         temporary frames (render ke baad delete kar sakte ho)
  output/         final MP4 files

Agar koi folder missing ho to khud bana do.

## Setup (jab user bole "is project ko setup karo" / "set up this project")
1. OS detect karo (Windows / macOS / Linux) aur user ko ek line mein batao.
2. Check karo kya installed hai: ffmpeg, ffprobe, python3 (3.9+) aur pip.
3. Jo missing ho use OS ke hisaab se install karo (macOS: Homebrew,
   Windows: winget, Linux: apt). Har install command chalane se pehle
   user se permission lo.
4. Python packages install karo: pillow, numpy.
5. Upar wala folder structure banao.
6. Test render karo: 3 second ka 1080x1920 sample video banao aur
   output/test.mp4 mein save karo. ffprobe se verify karo ki size
   1080x1920 hai aur video + audio dono streams hain.
7. Last mein chhota checklist dikhao: kya install hua, kya pehle se tha,
   kya fail hua. Kuch fail ho to exact error aur fix batao.

## Reel banane ka workflow
1. Topic aur length poocho (default: 30-45 second).
2. Hinglish script likho. Pehle 3 second mein strong hook. Ek line = ek idea.
3. Agar voiceover/ folder mein audio hai to wahi use karo. Duration
   ffprobe se nikalo. Pauses ffmpeg silencedetect se nikalo (noise=-32dB,
   d=0.18) aur unhi par scenes ki timing set karo. Voiceover nahi hai to
   user ko batao ki script se ElevenLabs jaisa tool use karke mp3 banaye
   aur voiceover/ folder mein daale.
4. Scenes plan karo: har scene voice ke ek phrase se match kare.
5. Frames render karo (Python + Pillow), phir ffmpeg se encode karo.
   Voiceover ke neeche halke sound effects mix karo (whoosh, pop, typing
   click, check ding).
6. Output output/ mein save karo aur user ko file ka naam batao.
7. Render ke baad kuch frames dekho aur check karo ki text kat nahi raha.

## Design rules (default style)
- Background: cream (#F8E4B0) aur crimson red (#AC080E) scenes alternate.
- Text: bahut bold sans-serif (Inter Black ya Poppins Bold), bade size,
  highlight words red ya white mein, kabhi kabhi outline text.
- Elements: step pills ("STEP 01"), cards, terminal box, checklist, icons,
  neeche progress bar (INTRO / STEPS / START).
- Motion: text neeche se slide-up + fade, cards pop, elements ek-ek karke
  aaye. Scene change tez aur clean. Hamesha voice ke saath sync.
- Safe zones: upar 220 px aur neeche 340 px khali rakho (app UI cover
  karta hai). Left/right margin kam se kam 80 px.
- Ek screen par max 3-4 lines text.

## Rules
- User ki koi file bina poochhe delete ya overwrite mat karo.
- Bade render se pehle chhota preview (kuch frames) dikhao.
- Copyrighted music ya images mat use karo. Sirf user ke assets ya khud
  banaye elements.
- Kuch unclear ho to ek chhota sawaal poochho, phir aage badho.
