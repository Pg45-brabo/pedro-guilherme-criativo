"""Gera a locução de um criativo frase por frase (Edge TTS, gratuito) e grava os tempos reais de cada frase.

Uso: python scripts/ad_voz.py examples/ads/<nome>_fala.json data/runs/ad_<nome>/voz
Vozes pt-BR do Edge: Francisca e Antonio (só português do Brasil). A Thalita é multilíngue e escorrega para sotaque espanhol.
Sem internet para o Edge TTS: no Mac a voz do sistema (Luciana) entra sozinha, ou force com VOZ=mac. Também dá para gerar a voz em qualquer outro site e salvar cada frase como <id>.mp3 na pasta de saída: frases com arquivo já existente são aproveitadas.
A voz é um rascunho: trocar por gravação humana ou outra voz refaz só este passo; a edição lê voz.mp3 e fala.json.
"""
import asyncio, json, os, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np

SR = 24000
PROXY = os.environ.get("HTTPS_PROXY")


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def trim(x, thr_db=-42, keep=0.03):
    idx = np.where(np.abs(x) > 10 ** (thr_db / 20))[0]
    if not len(idx):
        return x
    k = int(keep * SR)
    return x[max(idx[0] - k, 0): idx[-1] + k]


def tts_offline(text, voice, rate, out):
    """Voz offline (RHVoice, pacote apt rhvoice-brazilian-portuguese), para quando a rede bloqueia o Edge TTS."""
    rv = 100 + rate  # rate em % como no Edge (+5 = 5% mais rápido)
    subprocess.run(["RHVoice-test", "-p", voice, "-r", str(rv), "-o", str(out)], input=text.encode(), check=True, capture_output=True)


def tts_mac(text, rate, out):
    """Voz do macOS (comando say, grátis e offline). Fallback quando o Edge TTS não responde ou com VOZ=mac."""
    voice = os.environ.get("VOZ_MAC", "Luciana")
    wpm = int(175 * (1 + rate / 100))
    aiff = out.with_suffix(".aiff")
    subprocess.run(["say", "-v", voice, "-r", str(wpm), "-o", str(aiff), text], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(aiff), "-ar", "24000", "-b:a", "128k", str(out)], check=True)
    aiff.unlink(missing_ok=True)


async def tts(text, voice, rate, pitch, out):
    if os.environ.get("VOZ") == "mac" and shutil.which("say"):
        tts_mac(text, rate, out); return
    import edge_tts
    for k in range(7):
        try:
            await edge_tts.Communicate(text, voice, rate=f"{rate:+d}%", pitch=f"{pitch:+d}Hz", proxy=PROXY).save(str(out))
            if out.stat().st_size > 2000:
                return
        except Exception:
            await asyncio.sleep(1.5 * (k + 1))
    if shutil.which("say"):
        print("AVISO: Edge TTS indisponível, usando a voz do macOS (", os.environ.get("VOZ_MAC", "Luciana"), ")")
        tts_mac(text, rate, out); return
    raise RuntimeError("TTS falhou: " + text + ". Sem internet para o Edge TTS? Rode no seu computador, ou salve cada frase como <id>.mp3 na pasta da voz.")


def main(spec_path, out_dir):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    if "Multilingual" in spec["voice"]:
        print("AVISO: voz multilíngue pode soar com sotaque estrangeiro; prefira pt-BR-FranciscaNeural ou pt-BR-AntonioNeural")
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    parts, t, timeline = [], 0.0, []
    for p in spec["phrases"]:
        offline = spec["voice"].startswith("rhvoice:")
        f = out / f"{p['id']}.{'wav' if offline else 'mp3'}"
        if not f.exists():
            if offline:
                tts_offline(p["say"], spec["voice"].split(":", 1)[1], p["rate"], f)
            else:
                asyncio.run(tts(p["say"], spec["voice"], p["rate"], p["pitch"], f))
        x = trim(decode(f)); n = int(0.008 * SR)
        x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
        dur = len(x) / SR
        timeline.append({**p, "start": round(t, 3), "end": round(t + dur, 3)})
        gap = np.zeros(int(p["gap"] * SR), dtype=np.float32)
        parts += [x, gap]; t += dur + p["gap"]
    y = np.concatenate(parts[:-1]); total = len(y) / SR
    raw = out / "voz_raw.wav"
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    fc = ("[0:a]highpass=f=90,equalizer=f=3200:width_type=q:width=1.2:g=2.5,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90:makeup=2,aecho=0.8:0.9:22:0.10[v];"
          f"anoisesrc=color=pink:amplitude=0.0025:d={total + 0.5:.2f}:r={SR}[n];[v][n]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=44100[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-filter_complex", fc, "-map", "[o]", "-ar", "44100", "-b:a", "160k", str(out / "voz.mp3")], check=True)
    (out / "fala.json").write_text(json.dumps({"voice": spec["voice"], "seconds": round(total, 3), "phrases": timeline}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("voz", round(total, 1), "s,", len(timeline), "frases")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
