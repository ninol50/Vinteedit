"""Génère les voix (voix neuronales Piper), la piste audio et timeline.json."""
import json, subprocess, wave, struct, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "build"
os.makedirs(OUT, exist_ok=True)
FPS = 30
SR = 22050

# Usage : python3 build_audio.py <dossier_sortie> <episode.json>
EP = json.load(open(sys.argv[2] if len(sys.argv) > 2 else "episodes/01-guide.json"))
LINES = [(l["speaker"], l["say"], l["text"]) for l in EP["lines"]]
# Voix neuronales Piper (https://github.com/rhasspy/piper), modèles fr_FR téléchargés
# depuis huggingface.co/rhasspy/piper-voices dans le dossier $VOICES_DIR.
VOICES_DIR = os.environ.get("VOICES_DIR", "voices")
YZEN_VOICE = os.environ.get("YZEN_VOICE", "pierre")   # "pierre" ou "tom"
VOICE = {
    # femme : voix Siwis, ralentie et adoucie
    "femme": ["-m", f"{VOICES_DIR}/fr_FR-siwis-medium.onnx", "--length-scale", "0.84",
              "--noise-scale", "0.55", "--noise-w", "0.8", "--sentence-silence", "0.12"],
    # Yzen : voix d'homme lente et posée
    "yzen": (["-m", f"{VOICES_DIR}/fr_FR-tom-medium.onnx"] if YZEN_VOICE == "tom" else
             ["-m", f"{VOICES_DIR}/fr_FR-upmc-medium.onnx", "-s", "1"])
            + ["--length-scale", "0.9", "--noise-scale", "0.7", "--noise-w", "0.85", "--sentence-silence", "0.15"],
}
# pauses : 1.2 s avant la 1re réplique de Yzen (le nuage apparaît), sinon courtes
first_y = next(i for i, l in enumerate(LINES) if l[0] == "yzen")
GAP_BEFORE = [0.4 if i == 0 else 1.2 if i == first_y else 0.25 for i in range(len(LINES))]
TAIL = 3.2

def run(*a): subprocess.run(a, check=True, capture_output=True)

clips, t = [], 0.0
for i, (spk, say, show) in enumerate(LINES):
    raw = f"{OUT}/raw_{i}.wav"; fin = f"{OUT}/line_{i}.wav"
    subprocess.run([sys.executable, "-m", "piper", *VOICE[spk], "-f", raw], input=say.encode(),
                   check=True, capture_output=True)
    if spk == "femme":   # voix douce, petite voix intérieure : écho très léger
        af = (f"aresample={SR},highpass=f=90,lowpass=f=5200,"
              "equalizer=f=250:t=q:w=1:g=2,equalizer=f=3000:t=q:w=1.2:g=-5,"
              "equalizer=f=6500:t=q:w=1:g=-8,"
              "acompressor=threshold=-20dB:ratio=3:attack=15:release=200,"
              "aecho=0.85:0.4:40:0.06")
    else:                # sage : voix un peu plus grave + légère réverbération
        with wave.open(raw) as w0: rate = w0.getframerate()
        af = (f"asetrate={rate}*0.86,aresample={SR},atempo=1.163,highpass=f=60,lowpass=f=5000,"
              "equalizer=f=150:t=q:w=1:g=4,equalizer=f=3000:t=q:w=1.2:g=-5,"
              "equalizer=f=6000:t=q:w=1:g=-8,"
              "acompressor=threshold=-20dB:ratio=3:attack=15:release=200,"
              "aecho=0.85:0.5:60:0.08")
    run("ffmpeg", "-y", "-i", raw, "-af", af, "-ac", "1", "-ar", str(SR), fin)
    with wave.open(fin) as w:
        n = w.getnframes(); data = struct.unpack("<%dh" % n, w.readframes(n))
    t += GAP_BEFORE[i]
    dur = n / SR
    # amplitude par frame vidéo pour animer la bouche
    spf = SR // FPS
    amp = []
    for k in range(0, n, spf):
        seg = data[k:k+spf]
        amp.append(round((sum(abs(x) for x in seg) / max(1, len(seg))) / 6000, 3))
    m = max(amp) or 1
    amp = [round(min(1, a / m * 1.4), 3) for a in amp]
    clips.append({"speaker": spk, "text": show, "start": round(t, 3), "dur": round(dur, 3), "amp": amp, "file": fin})
    t += dur
total = round(t + TAIL, 3)

# piste voix complète
inputs, filt = [], []
for i, c in enumerate(clips):
    inputs += ["-i", c["file"]]
    filt.append(f"[{i}]adelay={int(c['start']*1000)}:all=1[a{i}]")
mix = "".join(f"[a{i}]" for i in range(len(clips)))
filt.append(f"{mix}amix=inputs={len(clips)}:normalize=0,apad,atrim=0:{total}[v]")
run("ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[v]", "-ar", "44100", f"{OUT}/voices.wav")

# musique d'ambiance zen (pad doux + petite cloche) générée
pad = (f"sine=f=220:d={total},volume=0.05[s1];sine=f=329.6:d={total},volume=0.035[s2];"
       f"sine=f=440:d={total},volume=0.02[s3];[s1][s2][s3]amix=inputs=3:normalize=0,"
       f"tremolo=f=0.25:d=0.5,lowpass=f=1200,afade=t=in:d=2,afade=t=out:st={total-2.5}:d=2.5[pad]")
bell_t = clips[first_y]["start"] - 1.2
bell = (f"sine=f=880:d=3,volume=0.25,afade=t=out:st=0:d=3,adelay={int(bell_t*1000)}:all=1,apad,atrim=0:{total}[bell]")
run("ffmpeg", "-y", "-filter_complex", f"{pad};{bell};[pad][bell]amix=inputs=2:normalize=0[m]",
    "-map", "[m]", "-ar", "44100", f"{OUT}/music.wav")
run("ffmpeg", "-y", "-i", f"{OUT}/voices.wav", "-i", f"{OUT}/music.wav", "-filter_complex",
    "[0]volume=1.4[v];[1]volume=0.8[m];[v][m]amix=inputs=2:normalize=0,alimiter=limit=0.95[o]",
    "-map", "[o]", "-ac", "2", "-ar", "44100", f"{OUT}/mix.wav")

for c, l in zip(clips, EP["lines"]):
    c.pop("file")
    for k in ("mood", "pray", "cta", "shake", "phone"):
        if k in l: c[k] = l[k]
json.dump({"hook": EP["hook"], "fps": FPS, "total": total, "bell": bell_t, "lines": clips}, open(f"{OUT}/timeline.json", "w"), ensure_ascii=False)
print("total", total, [(c["speaker"], c["start"], c["dur"]) for c in clips])
