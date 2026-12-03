"""Monta um criativo 9:16 a partir de uma receita JSON e da voz gerada por scripts/ad_voz.py.

Uso: python scripts/ad_montar.py examples/ads/<nome>.json data/runs/ad_<nome>
Cortes por bloco da fala, legenda palavra por palavra, grafismos (dados da receita, ligados às frases por ancoras
como "m1:start" ou "n3:end+0.5"), trilha baixa, efeitos de som, cartão final e versão leve para enviar.
Nada aqui publica ou gasta crédito.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PRONTOS = Path.home() / "Downloads" / "Criativos Prontos"  # destino dos vídeos finais; o resto fica em data/runs


def execute(args, cwd=None):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(f"FFmpeg falhou: {r.stderr[-2500:]}")


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(out.decode().strip())


def rel(p):
    """Caminho relativo à raiz do projeto (ou absoluto, se já for)."""
    p = Path(p)
    return p if p.is_absolute() else ROOT / p

W, H, FPS = 1080, 1920, 30
ORANGE, YELLOW = "&H001F8AFF", "&H001FD2FF"
HOT = {"2027", "sopa", "domingo", "dias", "700", "delivery", "molho", "60", "bônus", "big", "mac", "quarta",
       "método", "camadas", "pote", "29", "90", "firme", "seca", "sete", "trinta", "r"}
BAR_Y0, BAR_Y1 = 1296, 1456


def core(token):
    return re.sub(r"[^\wÀ-ÿ$,]", "", token)


# ---------- legenda ----------
def word_events(phrases):
    events = []
    for gi, p in enumerate(phrases):
        tokens = p.get("show", p["say"]).split()
        w = []
        for t in tokens:
            d = 0.10 + 0.04 * len(re.sub(r"\W", "", t))
            if t[-1] in ".?!":
                d += 0.25
            elif t[-1] in ",:;":
                d += 0.12
            w.append(d)
        scale = (p["end"] - p["start"]) / sum(w)
        t0 = p["start"]
        for t, d in zip(tokens, w):
            events.append({"word": t, "start": t0, "end": t0 + d * scale, "phrase": gi})
            t0 += d * scale
    return events


def groups(events):
    out, buf = [], []
    for e in events:
        if buf and buf[0]["phrase"] != e["phrase"]:
            out.append(buf); buf = []
        buf.append(e)
        if len(re.sub(r"\W", "", e["word"])) > 2 or e["word"][-1] in ".?!":
            out.append(buf); buf = []
    if buf:
        out.append(buf)
    return out


def ts(s):
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def captions_ass(events, font, path, end_time, hot_words=None):
    hot_set = HOT | {w.lower() for w in (hot_words or [])}
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Word,{font},122,{ORANGE},{ORANGE},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,11,2,2,40,40,470,1\n"
            f"Style: Hot,{font},136,{YELLOW},{YELLOW},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,2,2,40,40,470,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lines = []
    gs = groups(events)
    for i, g in enumerate(gs):
        hot = any(core(w["word"]).lower().strip(",") in hot_set for w in g)
        text = " ".join(re.sub(r"^[\"'“‘(]+|[.!?…,;:\"'”’)]+$", "", w["word"]).upper() for w in g)
        end = gs[i + 1][0]["start"] if i + 1 < len(gs) and gs[i + 1][0]["start"] - g[-1]["end"] < 0.25 else g[-1]["end"] + 0.05
        pop = r"{\fscx84\fscy84\t(0,90,\fscx100\fscy100)}"
        lines.append(f"Dialogue: 0,{ts(g[0]['start'])},{ts(min(end, end_time))},{'Hot' if hot else 'Word'},,0,0,0,,{pop}{text}")
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


# ---------- grafismos ----------
class Art:
    def __init__(self, font_file):
        self.ff = font_file

    def font(self, size):
        return ImageFont.truetype(self.ff, size)

    def canvas(self):
        return Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def pill(self, img, lines, cy, fill, fg, size=70, pad=40, radius=36, x=None, align="center", line_h=None):
        d = ImageDraw.Draw(img)
        f = self.font(size)
        lh = line_h or int(size * 1.28)
        tw = max(d.textbbox((0, 0), t, font=f)[2] for t in lines)
        bw, bh = tw + 2 * pad, lh * len(lines) + pad
        x0 = (W - bw) // 2 if x is None else x
        y0 = cy - bh // 2
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=radius, fill=fill)
        for i, t in enumerate(lines):
            col = fg[i] if isinstance(fg, list) else fg
            if align == "center":
                d.text((x0 + bw // 2, y0 + pad // 2 + i * lh), t, font=f, fill=col, anchor="mt")
            else:
                d.text((x0 + pad, y0 + pad // 2 + i * lh), t, font=f, fill=col, anchor="lt")
        return img

    def bar(self, out):
        img = self.canvas()
        ImageDraw.Draw(img).rectangle((0, BAR_Y0, W, BAR_Y1), fill=(0, 0, 0, 255))
        img.save(out)

    def arrow(self, img, cx, y, color=(255, 196, 0, 255), n=3):
        d = ImageDraw.Draw(img)
        for k in range(n):
            yy = y + k * 70
            d.line([(cx - 90, yy), (cx, yy + 60), (cx + 90, yy)], fill=color, width=26, joint="curve")

    def end_card(self, out, c):
        img = Image.new("RGB", (W, H), (0, 0, 0))
        d = ImageDraw.Draw(img)
        d.text((W // 2, 560), c["titulo"], font=self.font(104), fill=(255, 255, 255), anchor="mt")
        d.text((W // 2, 700), c["linha"], font=self.font(54), fill=(220, 220, 220), anchor="mt")
        d.text((W // 2, 800), c["preco"], font=self.font(150), fill=(255, 210, 31), anchor="mt")
        for i, t in enumerate(c["cta"]):
            d.text((W // 2, 1050 + i * 90), t, font=self.font(70), fill=(255, 255, 255), anchor="mt")
        y = 1290
        for color in ((200, 16, 46), (255, 196, 0), (255, 122, 0)):
            d.line([(W // 2 - 120, y), (W // 2, y + 85), (W // 2 + 120, y)], fill=color, width=34, joint="curve")
            y += 100
        img.save(out)


COLORS = {"branco": (255, 255, 255, 255), "preto": (0, 0, 0, 255), "ouro": (255, 210, 31, 255), "verde": (22, 160, 70, 255),
          "vermelho": (214, 40, 40, 255), "caixa": (0, 0, 0, 215)}


def anchor(expr, T):
    """'g1:start', 'n3:end+0.5', 'm7:start-0.1' ou número solto em segundos."""
    m = re.fullmatch(r"\s*(\w+):(start|end)\s*([+-]\s*[\d.]+)?\s*", expr)
    if not m:
        return float(expr)
    return T(m.group(1), m.group(2)) + (float(m.group(3).replace(" ", "")) if m.group(3) else 0.0)


def pill_box(pl):
    lh = int(pl["tamanho"] * 1.28)
    return pl["y"] - (lh * len(pl["linhas"]) + pl.get("pad", 40)) // 2, pl["y"] + (lh * len(pl["linhas"]) + pl.get("pad", 40)) // 2


def build_overlays(art, T, run, grafismos):
    """Cada grafismo: id, de, ate (ancoras), pills [{linhas,y,fundo,texto,tamanho,pad,x,alinha}], seta {y}. Retorna (png, t0, t1)."""
    ov = []
    for gr in grafismos:
        im = art.canvas()
        for pl in gr["pills"]:
            fg = COLORS[pl["texto"]]
            art.pill(im, pl["linhas"], pl["y"], COLORS[pl["fundo"]], [fg] if pl.get("x") is not None else fg, size=pl["tamanho"], pad=pl.get("pad", 40),
                     x=pl.get("x"), align="left" if pl.get("alinha") == "esquerda" else "center")
        if gr.get("seta"):
            art.arrow(im, W // 2, gr["seta"]["y"])
        p = run / f"ov_{gr['id']}.png"
        im.save(p)
        ov.append((p, round(anchor(gr["de"], T), 2), round(anchor(gr["ate"], T), 2)))
    # aviso: grafismos que aparecem juntos e ocupam o mesmo lugar (texto em cima de texto)
    boxes = [(gr["id"], t0, t1, [(pill_box(pl), (pl["y"], tuple(pl["linhas"]))) for pl in gr["pills"]]) for gr, (_, t0, t1) in zip(grafismos, ov)]
    for i, (ia, a0, a1, ba) in enumerate(boxes):
        for ib, b0, b1, bb in boxes[i + 1:]:
            if min(a1, b1) - max(a0, b0) > 0.05 and any(ka != kb and min(x1, y1) - max(x0, y0) > 8 for (x0, x1), ka in ba for (y0, y1), kb in bb):
                print(f"AVISO: grafismos '{ia}' e '{ib}' se sobrepõem na tela entre {max(a0, b0):.2f}s e {min(a1, b1):.2f}s")
    return ov


# ---------- cortes ----------
def seg_video(src, start, end, length, out, focus=0.5, split=False):
    """Um plano 9:16 de `length` s a partir de start. Se a fonte for curta, estica (câmera lenta leve)."""
    total = duration(src)
    end = min(end or total, total)
    avail = end - start
    if avail < 0.3:
        start, avail = max(0.0, end - 1.0), 1.0
    stretch = max(1.0, length / avail) if length > avail else 1.0
    stretch = min(stretch, 2.0)
    use = min(length / stretch, avail)
    start = min(start, max(0.0, total - use))
    return start, use, stretch


def filt_cover(w, h, focus, yfocus=0.5):
    return (f"crop=w='min(iw,ih*{w}/{h})':h='min(ih,iw*{h}/{w})':x='(iw-out_w)*{focus}':y='(ih-out_h)*{yfocus}',"
            f"scale={w}:{h}:flags=lanczos")


def render_segment(shot, length, input_dir, out, idx):
    if shot.get("type") == "still":
        png = input_dir / shot["f"]
        frames = max(1, round(length * FPS))
        fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:6,eq=brightness=-0.15[b];"
              f"[0:v]scale=1000:-2,zoompan=z='min(1+0.0009*on,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1000x{int(1000 * Image.open(png).height / Image.open(png).width) // 2 * 2}:fps={FPS}[f];"
              f"[b][f]overlay=(W-w)/2:(H-h)/2,fps={FPS},setsar=1,format=yuv420p[v]")
        execute(["-loop", "1", "-framerate", str(FPS), "-t", f"{length:.4f}", "-i", str(png), "-filter_complex", fc, "-map", "[v]",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-an", str(out)])
        return {"file": shot["f"], "seconds": round(length, 2)}
    if shot.get("type") == "split":
        parts = []
        for k, key in enumerate(("top", "bottom")):
            part = shot[key]
            src = input_dir / part["f"]
            s, use, st = seg_video(src, part.get("s", 0.0), part.get("e"), length, out, 0.5)
            half = out.with_name(out.stem + f"_{key}.mp4")
            lowres = Image.new("RGB", (1, 1)) and _width(src) <= 720
            vf = filt_cover(W, H // 2, part.get("focus", 0.5), part.get("yfocus", 0.5)) + (",unsharp=5:5:0.7" if lowres else "") + f",setpts={st}*PTS,fps={FPS},setsar=1,format=yuv420p"
            execute(["-ss", f"{s:.3f}", "-t", f"{use:.4f}", "-i", str(src), "-vf", vf, "-an", "-t", f"{length:.4f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", str(half)])
            parts.append(half)
        execute(["-i", str(parts[0]), "-i", str(parts[1]), "-filter_complex", "[0:v][1:v]vstack=inputs=2,format=yuv420p[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", str(out)])
        return {"file": f"{shot['top']['f']} + {shot['bottom']['f']}", "seconds": round(length, 2)}
    src = input_dir / shot["f"]
    s, use, st = seg_video(src, shot.get("s", 0.0), shot.get("e"), length, out, shot.get("focus", 0.5))
    lowres = _width(src) <= 720
    vf = filt_cover(W, H, shot.get("focus", 0.5)) + (",unsharp=5:5:0.7" if lowres else "") + f",setpts={st}*PTS,fps={FPS},setsar=1,format=yuv420p"
    execute(["-ss", f"{s:.3f}", "-t", f"{use:.4f}", "-i", str(src), "-vf", vf, "-an", "-t", f"{length:.4f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", str(out)])
    return {"file": shot["f"], "source_start": round(s, 2), "seconds": round(length, 2), "slowmo": round(st, 2)}


_WIDTHS = {}


def _width(path):
    if path not in _WIDTHS:
        _WIDTHS[path] = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width", "-of", "csv=p=0", str(path)]).decode().split()[0])
    return _WIDTHS[path]


# ---------- som ----------
SR = 44100


def sfx_track(pops, whooshes, total, out):
    y = np.zeros(int(total * SR) + SR, dtype=np.float32)
    rng = np.random.default_rng(7)
    for t in pops:
        n = int(0.09 * SR); x = np.arange(n) / SR
        w = np.sin(2 * np.pi * (900 + 500 * np.exp(-x * 40)) * x) * np.exp(-x * 45) * 0.35
        i = int(t * SR); y[i:i + n] += w[: len(y[i:i + n])]
    for t in whooshes:
        n = int(0.28 * SR); x = np.arange(n) / SR
        noise = rng.standard_normal(n).astype(np.float32)
        k = np.convolve(noise, np.ones(40) / 40, mode="same")
        env = np.sin(np.pi * x / 0.28) ** 2
        w = k * env * 0.20
        i = int(max(0, t - 0.1) * SR); y[i:i + n] += w[: len(y[i:i + n])]
    path = out.with_suffix(".wav")
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    return path


# ---------- principal ----------
def main(recipe_path, run_dir):
    r = json.loads(Path(recipe_path).read_text(encoding="utf-8"))
    run = Path(run_dir).resolve(); run.mkdir(parents=True, exist_ok=True)
    input_dir = ROOT / r["input_dir"]
    fala = json.loads((ROOT / r["fala"]).read_text(encoding="utf-8"))
    phrases = fala["phrases"]
    by_id = {p["id"]: p for p in phrases}

    def T(pid, edge):
        return by_id[pid][edge]

    # blocos: início = primeira frase, fim = início do próximo (a última recebe o respiro final)
    order, starts = [], {}
    for p in phrases:
        if p["block"] not in starts:
            order.append(p["block"]); starts[p["block"]] = p["start"]
    speech_end = phrases[-1]["end"]
    video_end = speech_end + r["tail_seconds"]
    bounds = {}
    for i, b in enumerate(order):
        bounds[b] = (0.0 if i == 0 else starts[b], starts[order[i + 1]] if i + 1 < len(order) else video_end)
    f_total = round(video_end * FPS)

    segs, plan, cursor, whooshes = [], [], 0, []
    for bi, b in enumerate(order):
        shots = r["blocos"][b]
        a, z = bounds[b]
        edge_a = cursor
        edge_z = round(z * FPS) if bi + 1 < len(order) else f_total
        n_frames = edge_z - edge_a
        wsum = sum(s.get("w", 1) for s in shots)
        acc, last = 0.0, edge_a
        for j, shot in enumerate(shots):
            acc += shot.get("w", 1)
            nxt = edge_z if j == len(shots) - 1 else edge_a + round(n_frames * acc / wsum)
            frames = max(2, nxt - last)
            seg = run / f"seg_{bi:02d}_{j}.mp4"
            info = render_segment(shot, frames / FPS, input_dir, seg, f"{bi}_{j}")
            info["block"] = b
            plan.append(info); segs.append(seg)
            if b == "mecanismo" and j > 0:
                whooshes.append(last / FPS)
            last += frames
        cursor = edge_z
    (run / "list.txt").write_text("".join(f"file '{s.name}'\n" for s in segs), encoding="utf-8")
    execute(["-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "body.mp4"], cwd=run)

    art = Art(str(rel(r["fonte"])))
    if r.get("barra", False):
        art.bar(run / "bar.png")
    art.end_card(run / "end_card.png", r["cartao_final"])
    overlays = build_overlays(art, T, run, r["grafismos"])
    captions_ass(word_events(phrases), r["fontes_nome"], run / "captions.ass", video_end, r.get("destaques"))

    end_s = r["end_card_seconds"]
    total = video_end + end_s
    use_bar = r.get("barra", False)
    inputs = ["-i", "body.mp4", "-i", "bar.png" if use_bar else "body.mp4"]
    for p, _, _ in overlays:
        inputs += ["-i", p.name]
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{end_s}", "-i", "end_card.png"]
    chain = (f"[0:v][1:v]overlay=0:0:enable='lt(t,{video_end:.2f})'[v0]" if use_bar else "[0:v]null[v0]")
    last = "v0"
    for k, (p, t0, t1) in enumerate(overlays):
        chain += f";[{last}][{k + 2}:v]overlay=0:0:enable='between(t,{t0},{t1})'[v{k + 1}]"
        last = f"v{k + 1}"
    chain += f";[{last}]ass=captions.ass:fontsdir='{rel(r['fontes_dir'])}'[main]"
    end_idx = len(overlays) + 2
    chain += f";[{end_idx}:v]scale={W}:{H},fps={FPS},setsar=1,format=yuv420p[end];[main]format=yuv420p[m2];[m2][end]concat=n=2:v=1:a=0[v]"
    execute([*inputs, "-filter_complex", chain, "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "video.mp4"], cwd=run)

    pops = [t0 for _, t0, _ in overlays]
    sfx = sfx_track(pops, whooshes, total, run / "sfx")
    voz = ROOT / r["voz"]
    musica = input_dir / r["musica"]
    afc = (f"[0:a]adelay=0|0,apad=whole_dur={total:.2f}[v];"
           f"[1:a]atrim=start=8,asetpts=PTS-STARTPTS,loudnorm=I=-38:TP=-8:LRA=7,afade=t=in:d=1.5,afade=t=out:st={total - 2.0:.2f}:d=2,apad=whole_dur={total:.2f}[m];"
           f"[2:a]volume=0.55,apad=whole_dur={total:.2f}[s];"
           f"[v][m][s]amix=inputs=3:duration=first:normalize=0,atrim=duration={total:.2f},alimiter=limit=0.95[a]")
    PRONTOS.mkdir(parents=True, exist_ok=True)
    out = PRONTOS / r.get("saida", f"criativo_{run.name.removeprefix('ad_')}.mp4")
    execute(["-i", str(voz), "-i", str(musica), "-i", str(sfx), "-filter_complex", afc, "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "audio.m4a"], cwd=run)
    execute(["-i", "video.mp4", "-i", "audio.m4a", "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(out)], cwd=run)
    leve = out.with_name(out.stem + "_leve.mp4")
    execute(["-i", str(out), "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "medium", "-crf", "27", "-maxrate", "1800k", "-bufsize", "3600k",
             "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", str(leve)])
    manifest = {"file": str(out), "leve": str(leve), "title": r["title"], "seconds": round(duration(out), 2), "cuts": len(plan) + 1,
                "voice": fala["voice"], "voice_seconds": fala["seconds"], "shots": plan, "sources": r["fontes_origem"]}
    (run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out, manifest["seconds"], "s,", manifest["cuts"], "cortes")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
