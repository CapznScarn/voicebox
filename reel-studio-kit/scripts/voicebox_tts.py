"""Voicebox ke Kokoro engine se 3 AM reel ki lines -> <outdir>/NN.wav
Usage: python voicebox_tts.py <voice_id> <outdir>   (Voicebox backend ka venv chahiye)"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import soundfile as sf
from backend.backends.kokoro_backend import KokoroTTSBackend

LINES = [
    "हर रात तीन बजे, मेरे घर फ़ूड डिलीवरी आती है।",
    "जो मैंने आर्डर ही नहीं की।",
    "पहली रात लगा, ग़लत एड्रेस होगा।",
    "पर बिल पर नाम मेरा था।",
    "एड्रेस भी मेरा।",
    "दूसरी रात, फिर वही आर्डर।",
    "दो लोगों का खाना।",
    "लेकिन मैं तो अकेले रहता हूँ।",
    "तीसरी रात, मैंने डिलीवरी वाले से पूछा।",
    "ये आर्डर करता कौन है?",
    "उसने मेरे पीछे देखा, और धीरे से बोला।",
    "वही, जो आपके पीछे खड़ी है।",
    "अभी, दो बज कर उनसठ मिनट हो रहे हैं।",
]


async def main(voice, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    tts = KokoroTTSBackend()
    await tts.load_model()
    prompt = {"voice_type": "preset", "preset_engine": "kokoro", "preset_voice_id": voice}
    for i, line in enumerate(LINES):
        audio, sr = await tts.generate(line, prompt, language="hi", seed=7)
        sf.write(out / f"{i:02d}.wav", audio, sr)


if __name__ == "__main__":
    asyncio.run(main(*sys.argv[1:3]))
