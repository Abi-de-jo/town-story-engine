"""Make the same test line in several free Microsoft voices / pitches, so you can match a reference voice.
    python tools/agent/try_voices.py <out_dir>          then:  python tools/agent/voice_pitch.py <out_dir>/*.wav ref.wav
Pick the closest, then set settings.json voice.edge_voice and voice.edge_pitch (e.g. "+38Hz")."""
import asyncio, edge_tts, os, subprocess, sys
T = "In this town, there's a shop where you can skip any day of your life. One ticket, and the day is gone."
C = [("en-US-AndrewNeural", "+0Hz"), ("en-US-AndrewNeural", "+30Hz"), ("en-US-BrianNeural", "+0Hz"),
     ("en-US-BrianNeural", "+30Hz"), ("en-US-BrianNeural", "+40Hz"), ("en-US-GuyNeural", "+20Hz"),
     ("en-US-EricNeural", "+30Hz"), ("en-US-ChristopherNeural", "+30Hz")]
out = sys.argv[1] if len(sys.argv) > 1 else "voice_tests"
os.makedirs(out, exist_ok=True)
async def go():
    for v, p in C:
        n = os.path.join(out, "%s_%s" % (v.split("-")[2], p.replace("+", "")))
        await edge_tts.Communicate(T, v, rate="+10%", pitch=p).save(n + ".mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", n + ".mp3", "-ac", "1", "-ar", "24000", n + ".wav"])
        print(n + ".wav")
asyncio.run(go())
