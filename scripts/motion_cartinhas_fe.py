"""Anúncio em motion graphics das Cartinhas de Fé (Natal), feito com as cartinhas reais do produto (9:16, 1080x1920, 30 fps).

Uso: python scripts/motion_cartinhas_fe.py <pasta_cartinhas> <pasta_saida> [quadros t1 t2 ...]
<pasta_cartinhas> tem os recortes igreja_XX.png, criancas_XX.png e anonovo_XX.png (tirados dos PDFs do produto).
Tempos vêm de <saida>/voz/fala.json (scripts/ad_voz.py). Sem voz ainda, estima os tempos pelo roteiro
(examples/ads/cartinhas_fe_fala.json) para aprovar quadros; o vídeo final sempre usa a voz real.
Fundo, brilhos e grafismos são desenhados aqui; nenhuma imagem é gerada por IA.
"""
import importlib.util, json, math, random, re, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
am = _load("ad_montar")
mc = _load("motion_cartinhas")

W, H, FPS = 1080, 1920, 30
T0, TAIL = 0.3, 1.6
GOLD = (222, 176, 80); CREAM = (250, 242, 226); WINE = (120, 18, 28); WHITE = (255, 255, 255)
GREEN = (37, 166, 90); DARK = (24, 6, 9)
FD = ROOT / "fonts"
POP, POPM = str(FD / "Poppins-Bold.ttf"), str(FD / "Poppins-Medium.ttf")
HOT = {"100", "130", "fé", "bônus", "30", "12", "centavos", "whatsapp", "r$", "14,90", "colorirem", "isso"}
_fc = {}


def F(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def clamp(x): return min(max(x, 0.0), 1.0)
def prog(t, a, d): return clamp((t - a) / d)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eb(x): x = clamp(x); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ---------- tempos ----------
def timeline(run):
    f = run / "voz" / "fala.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))["phrases"], True
    spec = json.loads((ROOT / "examples/ads/cartinhas_fe_fala.json").read_text(encoding="utf-8"))
    t, out = 0.0, []
    for p in spec["phrases"]:
        d = len(p["say"]) * 0.062 / p.get("rate", 1)
        out.append({**p, "start": round(t, 3), "end": round(t + d, 3)}); t += d + p["gap"]
    return out, False


# ---------- peças ----------
def background():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.42) / H) ** 2)
    k = np.clip(1 - r * 1.5, 0, 1)[..., None]
    a = np.array([92, 14, 22], np.float32); b = np.array([22, 4, 7], np.float32)
    img = (b + (a - b) * k).astype(np.uint8)
    return Image.fromarray(img)


class Bokeh:
    def __init__(self, n=46, seed=7):
        rnd = random.Random(seed)
        self.p = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(6, 26), rnd.uniform(-14, -40), rnd.uniform(0.15, 0.55), rnd.uniform(0, 6.28)) for _ in range(n)]

    def draw(self, img, t):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for x, y, r, v, a, ph in self.p:
            yy = (y + v * t) % (H + 60) - 30
            al = int(255 * a * (0.6 + 0.4 * math.sin(t * 1.3 + ph)))
            d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 210, 130, al))
        lay = lay.filter(ImageFilter.GaussianBlur(5))
        img.alpha_composite(lay)


def sprite(path, h, radius=18):
    im = Image.open(path).convert("RGB")
    w = int(im.width * h / im.height); im = im.resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    pad = 60
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0); ImageDraw.Draw(sh).rounded_rectangle((pad + 6, pad + 22, pad + w + 6, pad + h + 22), radius, fill=150)
    out.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    im = im.convert("RGBA"); im.putalpha(m); out.alpha_composite(im, (pad, pad))
    return out


def put(img, spr, cx, cy, ang=0.0, sc=1.0, al=1.0):
    if al <= 0.01 or sc <= 0.01: return
    s = spr
    if sc != 1: s = s.resize((max(1, int(s.width * sc)), max(1, int(s.height * sc))), Image.BILINEAR)
    if ang: s = s.rotate(ang, Image.BICUBIC, expand=True)
    if al < 1:
        a = s.getchannel("A").point(lambda v: int(v * al)); s = s.copy(); s.putalpha(a)
    img.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def pill(img, lines, cy, size=70, fill=WHITE, fg=DARK, al=1.0, sc=1.0, font=POP, cx=W // 2, pad=(46, 26), hot=None):
    if al <= 0.01: return
    f = F(font, int(size * sc)); lh = int(size * sc * 1.18)
    d0 = ImageDraw.Draw(img)
    ws = [d0.textlength(l, font=f) for l in lines]
    bw = int(max(ws) + 2 * pad[0] * sc); bh = int(lh * len(lines) + 2 * pad[1] * sc)
    lay = Image.new("RGBA", (bw, bh + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 8, bw, bh + 8), int(30 * sc), fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 0, bw, bh), int(30 * sc), fill=fill + (255,))
    for i, (l, w) in enumerate(zip(lines, ws)):
        c = hot if (hot and i == len(lines) - 1) else fg
        d.text(((bw - w) / 2, pad[1] * sc + i * lh - size * sc * 0.08), l, font=f, fill=c + (255,))
    if al < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al)))
    img.alpha_composite(lay, (int(cx - bw / 2), int(cy - bh / 2)))


def text_c(img, s, cy, size, fill=WHITE, font=POP, stroke=8, al=1.0, cx=W // 2):
    if al <= 0.01: return
    f = F(font, size); lay = Image.new("RGBA", (W, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    w = d.textlength(s, font=f)
    d.text(((W - w) / 2 + (cx - W // 2), size * 0.3), s, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=(30, 4, 8, 255))
    if al < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al)))
    img.alpha_composite(lay, (0, int(cy - size)))


def badge(img, cx, cy, sc, l1, l2, l3=""):
    if sc <= 0.01: return
    r = int(170 * sc)
    lay = Image.new("RGBA", (2 * r + 40, 2 * r + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = r + 20
    d.ellipse((c - r + 6, c - r + 14, c + r + 6, c + r + 14), fill=(0, 0, 0, 110))
    d.ellipse((c - r, c - r, c + r, c + r), fill=GOLD + (255,), outline=(255, 232, 170, 255), width=max(1, int(8 * sc)))
    d.ellipse((c - r + 18 * sc, c - r + 18 * sc, c + r - 18 * sc, c + r - 18 * sc), outline=(150, 105, 30, 255), width=max(1, int(3 * sc)))
    for s, y, sz in ((l1, -0.4, 118), (l2, 0.22, 46), (l3, 0.5, 34)):
        if not s: continue
        f = F(POP, max(1, int(sz * sc))); w = d.textlength(s, font=f)
        d.text((c - w / 2, c + y * r - sz * sc * 0.55), s, font=f, fill=(70, 12, 18, 255))
    img.alpha_composite(lay, (int(cx - c), int(cy - c)))


def wa_button(img, cy, sc, al):
    if al <= 0.01: return
    bw, bh = int(920 * sc), int(170 * sc)
    lay = Image.new("RGBA", (bw + 30, bh + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((8, 16, bw + 8, bh + 16), bh // 2, fill=(0, 0, 0, 110))
    d.rounded_rectangle((0, 0, bw, bh), bh // 2, fill=GREEN + (255,))
    f = F(POP, max(1, int(62 * sc))); s = "CHAMAR NO WHATSAPP"; w = d.textlength(s, font=f)
    d.text(((bw - w) / 2, bh / 2 - 62 * sc * 0.62), s, font=f, fill=WHITE + (255,))
    if al < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al)))
    img.alpha_composite(lay, (int(W / 2 - bw / 2), int(cy - bh / 2)))


# ---------- cena ----------
class Scene:
    def __init__(self, cards, run):
        cards = Path(cards)
        ph, self.real = timeline(run)
        for p in ph: p["start"] += T0; p["end"] += T0
        self.ph = {p["id"]: p for p in ph}; self.order = [p["id"] for p in ph]
        self.words = am.word_events(ph)
        self.total = ph[-1]["end"] + TAIL
        self.bg = background(); self.bokeh = Bokeh()
        ig = sorted(cards.glob("igreja_*.png")); kid = sorted(cards.glob("criancas_*.png")); ny = sorted(cards.glob("anonovo_*.png"))
        self.drop = [sprite(ig[i], 560) for i in (0, 5, 9)]
        self.fan = [sprite(p, 470) for p in (ig[1], ig[12], kid[0], ig[20], ig[3], kid[7], ig[28], ig[33], ig[16])]
        self.big_ig = sprite(ig[0], 760); self.big_kid = sprite(kid[0], 500)
        self.page = sprite(cards.parent / "pdf" / "igreja_03.png", 1180, radius=6)
        self.cut = sprite(ig[0], 640)
        self.ny = [sprite(ny[i], 520) for i in (0, 4, 9, 14, 21)]
        self.cta = [sprite(p, 430) for p in (ig[0], kid[0], ny[0])]

    def S(self, i): return self.ph[i]["start"]
    def E(self, i): return self.ph[i]["end"]

    def word_t(self, pid, k):
        ws = [w for w in self.words if w["phrase"] == self.order.index(pid)]
        return ws[min(k, len(ws) - 1)]["start"]

    def scene_of(self, t):
        cur = self.order[0]
        for pid in self.order:
            if t >= self.S(pid) - 0.12: cur = pid
        return cur

    def draw(self, t):
        img = self.bg.copy().convert("RGBA"); self.bokeh.draw(img, t)
        sc = self.scene_of(t); getattr(self, "s_" + sc)(img, t)
        self.caption(img, t)
        return img.convert("RGB")

    # gancho: cartinhas caem na tela, título da igreja no topo
    def s_g1(self, img, t):
        for i, (spr, x, ang) in enumerate(zip(self.drop, (330, 760, 540), (-12, 9, -2))):
            p = eb(prog(t, 0.05 + i * 0.28, 0.6))
            put(img, spr, x, -500 + (1060 + i * 20 - -500) * p, ang * (2 - p))
        pill(img, ["Lembrancinha de Natal", "da igreja?"], 330, 74, al=eo(prog(t, 0.9, 0.3)), sc=0.9 + 0.1 * eb(prog(t, 0.9, 0.35)), hot=WINE)

    # prova: leque com 100 cartinhas
    def s_p1(self, img, t):
        a = self.S("p1"); n = len(self.fan)
        for i, spr in enumerate(self.fan):
            p = eo(prog(t, a + i * 0.06, 0.55))
            ang = (i - (n - 1) / 2) * 9 * p
            rad = math.radians(ang)
            cx = W / 2 + math.sin(rad) * 520; cy = 1560 - math.cos(rad) * 520
            put(img, spr, cx, cy, -ang, al=p)
        badge(img, 800, 380, eb(prog(t, a + 0.35, 0.45)), "100", "cartinhas", "pra imprimir")

    # conteúdo: mensagem de fé + desenho pra colorir
    def s_c1(self, img, t):
        a = self.S("c1"); tk = self.word_t("c1", 7)
        p1 = eo(prog(t, a, 0.45)); p2 = eo(prog(t, tk - 0.2, 0.45))
        put(img, self.big_ig, 330 + (1 - p1) * -500, 930, 5 - 2 * p1)
        put(img, self.big_kid, 770 + (1 - p2) * 600, 1010, -6 + 2 * p2)
        pill(img, ["mensagem + versículo"], 380, 50, fill=CREAM, fg=WINE, al=p1, cx=380)
        pill(img, ["pra colorir"], 520, 54, fill=GOLD, fg=DARK, al=p2, cx=780)

    # como: folha A4 → recorta → entrega
    def s_m1(self, img, t):
        a = self.S("m1"); t2 = self.word_t("m1", 1); t3 = self.word_t("m1", 2)
        p = eo(prog(t, a, 0.45)); pc = eo(prog(t, t2, 0.5)); pe = eo(prog(t, t3, 0.5))
        put(img, self.page, W / 2, 1000 + (1 - p) * 900, 0, sc=1 - 0.25 * pc, al=1 - 0.75 * pe)
        if pc > 0:
            put(img, self.cut, W / 2 - 170 * (1 - pe), 820 + 200 * pe, -6 * pc + 10 * pe, sc=0.6 + 0.4 * pc)
        steps = ["Imprime", "Recorta", "Entrega"]
        for i, (s, ts_) in enumerate(zip(steps, (a, t2, t3))):
            q = eo(prog(t, ts_, 0.3))
            pill(img, [f"{i + 1}. {s}"], 300, 56, fill=GOLD if i == 2 else WHITE, al=q, sc=0.9 + 0.1 * q, cx=200 + i * 340, pad=(30, 20))

    # bônus de Ano Novo
    def s_b1(self, img, t):
        a = self.S("b1"); n = len(self.ny)
        for i, spr in enumerate(self.ny):
            p = eb(prog(t, a + 0.15 + i * 0.09, 0.5))
            put(img, spr, W / 2 + (i - (n - 1) / 2) * 150, 1080 + (1 - p) * 1100, (i - (n - 1) / 2) * 7)
        pill(img, ["BÔNUS", "+30 de Ano Novo"], 380, 76, fill=GOLD, fg=DARK, al=eo(prog(t, a, 0.3)), sc=0.85 + 0.15 * eb(prog(t, a, 0.4)))

    # ancoragem: conta verificável
    def s_a1(self, img, t):
        a = self.S("a1"); e = self.E("a1"); m = (a + e) / 2
        for i, spr in enumerate(self.fan[:5]):
            put(img, spr, 180 + i * 180, 1180 + (i % 2) * 40, (i - 2) * 6, sc=0.75, al=0.55)
        text_c(img, "130 cartinhas", 470, 120, al=eo(prog(t, a, 0.3)))
        text_c(img, "R$ 14,90 ÷ 130", 690, 96, fill=CREAM, al=eo(prog(t, a + 0.5, 0.3)))
        q = eb(prog(t, m, 0.45))
        if q > 0: pill(img, ["= R$ 0,11 cada"], 900, 96, fill=GOLD, fg=DARK, sc=max(q, 0.05))

    # CTA
    def s_cta(self, img, t):
        a = self.S("cta")
        for i, (spr, x, ang) in enumerate(zip(self.cta, (300, 780, 540), (-10, 9, 0))):
            p = eo(prog(t, a + i * 0.1, 0.45))
            put(img, spr, x, 820 + (1 - p) * 300, ang, al=p)
        pill(img, ["a partir de", "R$ 14,90"], 330, 84, fill=CREAM, fg=DARK, hot=WINE, al=eo(prog(t, a + 0.2, 0.3)))
        pulse = 1 + 0.04 * math.sin((t - a) * 6) * (t > a + 0.9)
        wa_button(img, 1310, eb(prog(t, a + 0.5, 0.45)) * pulse, 1)

    # legenda palavra por palavra (faixa entre y 1480 e 1700)
    def caption(self, img, t):
        for g in am.groups(self.words):
            if g[0]["start"] <= t < g[-1]["end"] + 0.08:
                s = " ".join(w["word"] for w in g).upper()
                hot = any(w["word"].strip(".,;:!?").lower() in HOT for w in g)
                size = 112
                while ImageDraw.Draw(img).textlength(s, font=F(POP, size)) > W - 100 and size > 60: size -= 6
                text_c(img, s, 1620, size, fill=GOLD if hot else WHITE, stroke=10)
                return


def captions_ass(scene, path):
    """Legenda já é desenhada nos quadros; este arquivo fica só como registro de tempos."""
    lines = [f"{g[0]['start']:.2f}-{g[-1]['end']:.2f} " + " ".join(w["word"] for w in g) for g in am.groups(scene.words)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(cards, out_dir, only=None, sem_voz=False):
    run = Path(out_dir); run.mkdir(parents=True, exist_ok=True)
    scene = Scene(cards, run)
    if not scene.real: print("AVISO: sem voz/fala.json, tempos estimados (só para aprovar quadros)")
    if only:
        for t in only:
            scene.draw(t).save(run / f"quadro_{t:05.2f}.png"); print("quadro", t)
        return
    if not scene.real and not sem_voz: sys.exit("Gere a voz antes (ou use 'sem_voz' para uma versão só com trilha e legenda): python scripts/ad_voz.py examples/ads/cartinhas_fe_fala.json " + str(run / "voz"))
    dur = scene.total; captions_ass(scene, run / "legenda_tempos.txt"); mc.music(run / "musica.wav", dur)
    silent = run / "mudo.mp4"
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    n = int(dur * FPS)
    for k in range(n):
        wr.stdin.write(scene.draw(k / FPS).tobytes())
        if k % 90 == 0: print("quadro", k, "/", n, flush=True)
    wr.stdin.close(); wr.wait()
    am.PRONTOS.mkdir(parents=True, exist_ok=True)
    out = am.PRONTOS / "criativo_cartinhas_fe.mp4"
    if sem_voz:
        out = am.PRONTOS / "criativo_cartinhas_fe_sem_voz.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(run / "musica.wav"), "-filter_complex", "[1:a]volume=0.9,loudnorm=I=-15:TP=-1.5:LRA=9[a]",
                        "-map", "0:v", "-map", "[a]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
        leve = am.PRONTOS / "criativo_cartinhas_fe_sem_voz_leve.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "medium", "-crf", "27", "-maxrate", "2000k", "-bufsize", "4000k",
                        "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", str(leve)], check=True)
        print(out, f"{dur:.1f}s"); print(leve); return
    fc = (f"[1:a]adelay={int(T0 * 1000)}|{int(T0 * 1000)},apad=whole_dur={dur:.2f}[v];[2:a]volume=0.55[m];[v][m]amix=inputs=2:normalize=0:duration=first,"
          "loudnorm=I=-15:TP=-1.5:LRA=9[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(run / "voz" / "voz.mp3"), "-i", str(run / "musica.wav"), "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
    leve = am.PRONTOS / "criativo_cartinhas_fe_leve.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "medium", "-crf", "27", "-maxrate", "2000k", "-bufsize", "4000k",
                    "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", str(leve)], check=True)
    print(out, f"{dur:.1f}s"); print(leve)


if __name__ == "__main__":
    only = [float(x) for x in sys.argv[4:]] if len(sys.argv) > 3 and sys.argv[3] == "quadros" else None
    main(sys.argv[1], sys.argv[2], only, sem_voz=len(sys.argv) > 3 and sys.argv[3] == "sem_voz")
