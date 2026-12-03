"""Criativo 2 das Cartinhas de Fé: "O Relógio da Virada" (Ano Novo, célula, culto da virada). 9:16, 1080x1920, 30 fps.

Uso: python scripts/motion_anonovo.py <pasta_cartinhas> <pasta_saida> [quadros t1 t2 ... | sem_voz]
<pasta_cartinhas>: recortes de scripts/recortar_cartinhas.py (igreja_XX, criancas_XX, anonovo_XX).
Tempos de <saida>/voz/fala.json (scripts/ad_voz.py examples/ads/cartinhas_anonovo_fala.json <saida>/voz);
sem voz, estima pelo roteiro (só para aprovar quadros).
Estética diferente do criativo 1: azul-marinho e dourado, relógio digital, cortes secos na batida (112 BPM).
Fundo, relógio, fogos e trilha são gerados aqui; as cartinhas são as reais do produto.
"""
import importlib.util, json, math, random, subprocess, sys, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("fe", ROOT / "scripts" / "motion_cartinhas_fe.py")
fe = importlib.util.module_from_spec(_s); _s.loader.exec_module(fe)
am = fe.am
F, put, pill, text_c, wa_button, sprite = fe.F, fe.put, fe.pill, fe.text_c, fe.wa_button, fe.sprite
prog, eo, eb, POP = fe.prog, fe.eo, fe.eb, fe.POP

W, H, FPS = 1080, 1920, 30
T0, TAIL = 0.25, 1.8
BPM = 112; BEAT = 60 / BPM
NAVY = (10, 20, 52); GOLD = (232, 186, 82); WHITE = (255, 255, 255); DARK = (8, 12, 30)
FALA = ROOT / "examples/ads/cartinhas_anonovo_fala.json"
HOT = {"célula?", "trinta", "30", "cem", "100", "130", "14,90.", "12", "centavos", "whatsapp", "virada.", "versículo."}


def timeline(run):
    f = run / "voz" / "fala.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))["phrases"], True
    spec = json.loads(FALA.read_text(encoding="utf-8")); t, out = 0.0, []
    for p in spec["phrases"]:
        d = len(p["say"]) * 0.060
        out.append({**p, "start": round(t, 3), "end": round(t + d, 3)}); t += d + p["gap"]
    return out, False


def background():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.4) / H) ** 2)
    k = np.clip(1 - r * 1.4, 0, 1)[..., None]
    a = np.array([22, 42, 98], np.float32); b = np.array([4, 8, 22], np.float32)
    return Image.fromarray((b + (a - b) * k).astype(np.uint8))


class Stars:
    def __init__(self, n=90, seed=3):
        rnd = random.Random(seed)
        self.p = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 4.5), rnd.uniform(0, 6.28), rnd.uniform(0.6, 2.2)) for _ in range(n)]

    def draw(self, img, t):
        d = ImageDraw.Draw(img)
        for x, y, r, ph, sp in self.p:
            a = int(120 + 120 * math.sin(t * sp + ph))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 225, 150, max(a, 0)))


def fireworks(img, t, t0, cx, cy, seed, n=46, rad=330):
    p = prog(t, t0, 1.3)
    if p <= 0 or p >= 1: return
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        ang = 2 * math.pi * i / n + rnd.uniform(-0.05, 0.05); sp = rnd.uniform(0.75, 1.0)
        rr = rad * sp * eo(p); fall = 90 * p * p
        x = cx + math.cos(ang) * rr; y = cy + math.sin(ang) * rr + fall
        al = int(255 * (1 - p) ** 1.2); s = 5 * (1 - p) + 2
        d.ellipse((x - s, y - s, x + s, y + s), fill=GOLD + (al,))
        x2 = cx + math.cos(ang) * rr * 0.8; y2 = cy + math.sin(ang) * rr * 0.8 + fall * 0.8
        d.line((x2, y2, x, y), fill=(255, 230, 170, al // 2), width=3)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
    img.alpha_composite(lay)


def clock(img, t, label, sc=1.0, al=1.0):
    f = F(POP, int(170 * sc)); lay = Image.new("RGBA", (W, int(420 * sc)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    w = d.textlength(label, font=f)
    bw = w + 120 * sc; x0 = (W - bw) / 2
    d.rounded_rectangle((x0, 30 * sc, x0 + bw, 330 * sc), int(40 * sc), fill=(4, 8, 22, 230), outline=GOLD + (255,), width=max(2, int(6 * sc)))
    d.text(((W - w) / 2, 50 * sc), label, font=f, fill=GOLD + (255,))
    if al < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al)))
    img.alpha_composite(lay, (0, int(820 - 180 * sc)))


class Scene:
    def __init__(self, cards, run):
        cards = Path(cards)
        ph, self.real = timeline(run)
        for p in ph: p["start"] += T0; p["end"] += T0
        self.ph = {p["id"]: p for p in ph}; self.order = [p["id"] for p in ph]
        self.words = am.word_events(ph); self.total = ph[-1]["end"] + TAIL
        self.bg = background(); self.stars = Stars()
        ig = sorted(cards.glob("igreja_*.png")); kid = sorted(cards.glob("criancas_*.png")); ny = sorted(cards.glob("anonovo_*.png"))
        self.ny = [sprite(ny[i], 760) for i in (0, 9, 4, 21, 14)]
        self.xmas = [sprite(p, 800) for p in (ig[0], kid[0], ig[13], ig[22], kid[5], ig[31], ig[7], kid[12])]
        pg = sorted((cards.parent / "pdf").glob("anonovo_*.png"))
        self.page = sprite(pg[2] if len(pg) > 2 else ny[0], 980, radius=6)
        self.cut = sprite(ny[0], 660)
        self.stack = [sprite(p, 470) for p in (ig[0], ny[0], kid[0], ny[9], ig[5])]

    def S(self, i): return self.ph[i]["start"]
    def E(self, i): return self.ph[i]["end"]

    def scene_of(self, t):
        cur = self.order[0]
        for pid in self.order:
            if t >= self.S(pid) - 0.08: cur = pid
        return cur

    def draw(self, t):
        img = self.bg.copy().convert("RGBA"); self.stars.draw(img, t)
        getattr(self, "s_" + self.scene_of(t))(img, t)
        self.caption(img, t)
        # flash branco curto em cada troca de cena (corte seco)
        for pid in self.order[1:]:
            q = prog(t, self.S(pid) - 0.08, 0.16)
            if 0 < q < 1:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - abs(2 * q - 1))))))
        return img.convert("RGB")

    # gancho: relógio 23:59 batendo
    def s_g1(self, img, t):
        e = self.E("g1"); sec = min(59, 50 + int(t / BEAT))
        beat = (t % BEAT) / BEAT; sc = 1.0 + 0.06 * (1 - eo(beat * 3))
        clock(img, t, f"23:59:{sec:02d}", sc)
        pill(img, ["Lembrancinha", "da virada?"], 330, 86, al=eo(prog(t, 0.15, 0.25)), sc=0.9 + 0.1 * eb(prog(t, 0.15, 0.3)), hot=(170, 120, 20))
        text_c(img, "ÚLTIMA CÉLULA DO ANO", 1180, 64, fill=WHITE, al=eo(prog(t, e - 1.3, 0.3)))

    # prova: cartinhas de Ano Novo batendo na tela, uma por batida
    def s_p1(self, img, t):
        a = self.S("p1")
        n = min(len(self.ny), 1 + int((t - a) / (BEAT * 0.75)))
        for i in range(n):
            ti = a + i * BEAT * 0.75; q = eo(prog(t, ti, 0.18))
            put(img, self.ny[i], W / 2 + (i - 2) * 26, 930 + (i - 2) * 10, (i - 2) * 4, sc=1.35 - 0.35 * q)
        fe.badge(img, 860, 330, eb(prog(t, a + 0.2, 0.35)), "+30", "de Ano Novo", "com versículo")

    # oferta: troca rápida das 100 de Natal
    def s_c1(self, img, t):
        a = self.S("c1"); k = int((t - a) / 0.28) % len(self.xmas)
        put(img, self.xmas[k], W / 2, 960, 0, sc=1.0 + 0.04 * (1 - ((t - a) % 0.28) / 0.28))
        fe.badge(img, 230, 330, eb(prog(t, a + 0.1, 0.35)), "+100", "de Natal", "e de colorir")

    # como: folha azul → recorte → entrega na célula / culto da virada
    def s_m1(self, img, t):
        a = self.S("m1"); e = self.E("m1"); mid = a + (e - a) * 0.45
        p = eo(prog(t, a, 0.35)); pc = eo(prog(t, mid - 0.3, 0.4))
        put(img, self.page, W / 2, 950 + (1 - p) * 900, 0, sc=1 - 0.2 * pc, al=1 - 0.7 * pc)
        if pc > 0: put(img, self.cut, W / 2, 930, -4 * pc, sc=0.55 + 0.45 * pc)
        pill(img, ["IMPRIME EM CASA"], 300, 60, fill=WHITE, al=p)
        pill(img, ["célula · culto da virada"], 420, 52, fill=GOLD, fg=DARK, al=eo(prog(t, mid, 0.3)))

    # preço: contador até 130
    def s_a1(self, img, t):
        a = self.S("a1"); e = self.E("a1")
        n = int(130 * eo(prog(t, a, max(0.6, (e - a) * 0.55))))
        for i, spr in enumerate(self.stack):
            put(img, spr, 170 + i * 185, 1230 + (i % 2) * 40, (i - 2) * 7, sc=0.75, al=0.7)
        text_c(img, f"{n}", 600, 260, fill=GOLD, stroke=12)
        text_c(img, "cartinhas", 760, 90, fill=WHITE)
        q = eb(prog(t, a + (e - a) * 0.6, 0.35))
        if q > 0: pill(img, ["por R$ 14,90"], 960, 96, fill=WHITE, fg=DARK, sc=max(q, 0.05))

    # ancoragem: R$ 0,11 cada com estouro dourado
    def s_b1(self, img, t):
        a = self.S("b1")
        fireworks(img, t, a, W / 2, 760, 11, rad=420)
        q = eb(prog(t, a, 0.35))
        text_c(img, "MENOS DE", 560, 80, fill=WHITE, al=eo(prog(t, a, 0.2)))
        if q > 0: pill(img, ["R$ 0,11 cada"], 800, 130, fill=GOLD, fg=DARK, sc=max(q, 0.05))
        text_c(img, "R$ 14,90 ÷ 130", 1040, 64, fill=(200, 210, 240), al=eo(prog(t, a + 0.4, 0.3)))

    # CTA: fogos + botão
    def s_cta(self, img, t):
        a = self.S("cta")
        for k, (cx, cy) in enumerate(((280, 520), (800, 430), (560, 300), (300, 760), (820, 720))):
            fireworks(img, t, a + k * 0.45, cx, cy, 20 + k, rad=240)
        for i, (spr, x, ang) in enumerate(zip(self.stack[:3], (320, 760, 540), (-9, 9, 0))):
            pp = eo(prog(t, a + i * 0.08, 0.35))
            put(img, spr, x, 900 + (1 - pp) * 300, ang, al=pp)
        pill(img, ["130 cartinhas", "R$ 14,90"], 330, 78, fill=WHITE, fg=DARK, hot=(160, 110, 10), al=eo(prog(t, a, 0.25)))
        pulse = 1 + 0.045 * math.sin((t - a) * 7) * (t > a + 0.8)
        wa_button(img, 1330, eb(prog(t, a + 0.35, 0.4)) * pulse, 1)

    def caption(self, img, t):
        for g in am.groups(self.words):
            if g[0]["start"] <= t < g[-1]["end"] + 0.08:
                s = " ".join(w["word"] for w in g).upper()
                hot = any(w["word"].lower() in HOT or w["word"].strip(".,;:!?").lower() in HOT for w in g)
                size = 118
                while ImageDraw.Draw(img).textlength(s, font=F(POP, size)) > W - 100 and size > 60: size -= 6
                text_c(img, s, 1620, size, fill=GOLD if hot else WHITE, stroke=11)
                return


def music(path, dur, scene):
    """Trilha sintética 112 BPM: bumbo grave na batida, tique de relógio no contratempo, pad em Ré menor e estouros nas trocas."""
    sr = 44100; n = int(dur * sr); tt = np.arange(n) / sr; y = np.zeros(n, np.float32)
    def add(sig, at, g):
        i = int(at * sr); j = min(n, i + len(sig))
        if i < n: y[i:j] += (sig[:j - i] * g).astype(np.float32)
    lk = np.arange(int(0.35 * sr)) / sr
    kick = np.sin(2 * np.pi * (48 + 90 * np.exp(-lk * 30)) * lk) * np.exp(-lk * 9)
    tick = np.random.default_rng(1).standard_normal(int(0.03 * sr)) * np.exp(-np.arange(int(0.03 * sr)) / sr * 220)
    boom = np.random.default_rng(2).standard_normal(int(0.9 * sr)) * np.exp(-np.arange(int(0.9 * sr)) / sr * 5)
    b = 0.0
    while b < dur - 0.3:
        add(kick, b, 0.55); add(tick, b + BEAT / 2, 0.18); b += BEAT
    chords = [(146.83, 174.61, 220.0), (116.54, 146.83, 174.61), (130.81, 164.81, 196.0), (110.0, 138.59, 164.81)]
    bar = BEAT * 4
    for k in range(int(dur / bar) + 1):
        c = chords[k % 4]; i = int(k * bar * sr); j = min(n, int((k + 1) * bar * sr))
        seg = tt[i:j] - k * bar
        env = np.minimum(1, seg / 0.4) * np.minimum(1, (bar - seg) / 0.3)
        y[i:j] += (sum(np.sin(2 * np.pi * f * tt[i:j]) + 0.3 * np.sin(4 * np.pi * f * tt[i:j]) for f in c) * 0.035 * env).astype(np.float32)
    for pid in scene.order[1:]:
        add(boom, scene.S(pid) - 0.05, 0.10)
    add(boom, scene.S("b1"), 0.2); add(boom, scene.S("cta"), 0.2)
    fade = np.minimum(1, np.minimum(tt / 0.2, (dur - tt) / 1.2)).astype(np.float32); y *= fade
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())


def main(cards, out_dir, only=None, sem_voz=False):
    run = Path(out_dir); run.mkdir(parents=True, exist_ok=True); scene = Scene(cards, run)
    if not scene.real: print("AVISO: sem voz/fala.json, tempos estimados (só para aprovar quadros)")
    if only:
        for t in only: scene.draw(t).save(run / f"quadro_{t:05.2f}.png"); print("quadro", t)
        return
    if not scene.real and not sem_voz:
        sys.exit("Gere a voz antes: python scripts/ad_voz.py examples/ads/cartinhas_anonovo_fala.json " + str(run / "voz"))
    dur = scene.total; music(run / "musica.wav", dur, scene)
    silent = run / "mudo.mp4"
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    for k in range(int(dur * FPS)):
        wr.stdin.write(scene.draw(k / FPS).tobytes())
        if k % 90 == 0: print("quadro", k, "/", int(dur * FPS), flush=True)
    wr.stdin.close(); wr.wait()
    am.PRONTOS.mkdir(parents=True, exist_ok=True)
    nome = "criativo_cartinhas_anonovo" + ("_sem_voz" if sem_voz else "")
    out = am.PRONTOS / f"{nome}.mp4"
    if sem_voz:
        ins, fc = ["-i", str(run / "musica.wav")], "[1:a]loudnorm=I=-15:TP=-1.5:LRA=9[a]"
    else:
        ins = ["-i", str(run / "voz" / "voz.mp3"), "-i", str(run / "musica.wav")]
        fc = (f"[1:a]adelay={int(T0 * 1000)}|{int(T0 * 1000)},apad=whole_dur={dur:.2f}[v];[2:a]volume=0.6[m];[v][m]amix=inputs=2:normalize=0:duration=first,"
              "loudnorm=I=-15:TP=-1.5:LRA=9[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), *ins, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-t", f"{dur:.3f}",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
    leve = am.PRONTOS / f"{nome}_leve.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "medium", "-crf", "27", "-maxrate", "2000k", "-bufsize", "4000k",
                    "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", str(leve)], check=True)
    print(out, f"{dur:.1f}s"); print(leve)


if __name__ == "__main__":
    a = sys.argv
    only = [float(x) for x in a[4:]] if len(a) > 3 and a[3] == "quadros" else None
    main(a[1], a[2], only, sem_voz=len(a) > 3 and a[3] == "sem_voz")
