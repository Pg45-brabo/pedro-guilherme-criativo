"""Anúncio em motion graphics das Cartinhas de Natal com Mensagens de Fé (9:16, 1080x1920, 30 fps).

Fotos e vídeos de enfeites vêm do Mixkit (licença gratuita para uso comercial); aqui só se monta, anima e escreve o texto.
Uso: python scripts/motion_cartinhas.py <pasta_clipes> <pasta_saida> [quadros t1 t2 t3 ...]
Com tempos no fim, salva só esses quadros (aprovação). Sem tempos, renderiza o vídeo inteiro.
Depende de: <saida>/bg.mp4 (fundo), <saida>/voz/voz.mp3 e fala.json (scripts/ad_voz.py).
"""
import importlib.util, io, json, math, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ad_montar", ROOT / "scripts" / "ad_montar.py")
am = importlib.util.module_from_spec(spec); spec.loader.exec_module(am)

W, H, FPS = 1080, 1920, 30
T0 = 0.4          # respiro antes da voz
TAIL = 1.5        # respiro depois da voz
GOLD = (212, 166, 74)
CREAM = (246, 238, 220)
WINE = (122, 20, 28)
WHITE = (255, 255, 255)
FD = str(ROOT / "fonts") + "/"
LORA = FD + "Lora-Variable.ttf"
LORAI = FD + "Lora-Italic-Variable.ttf"
POP = FD + "Poppins-Bold.ttf"
POPM = FD + "Poppins-Medium.ttf"


def font(path, size, var=None):
    f = ImageFont.truetype(path, size)
    if var:
        f.set_variation_by_name(var)
    return f


def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_io(x): x = min(max(x, 0), 1); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def ease_back(x): x = min(max(x, 0), 1); c = 1.5; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def clamp01(x): return min(max(x, 0.0), 1.0)
def prog(t, a, d): return clamp01((t - a) / d)


# ---------- texto ----------
def wrap(draw, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= maxw:
            cur = trial
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def text_c(img, xy, s, f, fill, stroke=0, stroke_fill=(40, 4, 8)):
    ImageDraw.Draw(img).text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=stroke_fill)


def head(img, lines, y, alpha=1.0):
    """Título no topo. lines = [(texto, cor, tamanho)], cada linha centrada; sombra suave."""
    layer = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    yy = 0
    for s, col, size in lines:
        f = font(LORA, size, "Bold")
        d.text((W // 2 + 3, yy + size // 2 + 5), s, font=f, fill=(20, 0, 4, 190), anchor="mm")
        d.text((W // 2, yy + size // 2), s, font=f, fill=col + (255,), anchor="mm")
        yy += int(size * 1.18)
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(layer, (0, y), layer)


# ---------- cartas ----------
def noise_paper(w, h):
    base = np.zeros((h, w, 3), np.float32)
    grad = np.linspace(1.0, 0.955, h)[:, None, None]
    base[:] = np.array(CREAM, np.float32) * grad
    rng = np.random.default_rng(7)
    base += rng.normal(0, 2.2, (h, w, 1))
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


def still(clips, name, t, box, size):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(Path(clips) / name), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                         capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB").crop(box)
    return im.resize(size, Image.LANCZOS)


def sprite(face, radius=16, pad=70, shadow=0.55, lift=26):
    """Papel com cantos suaves + sombra para parecer pousado numa mesa."""
    w, h = face.size
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    sh = Image.new("L", out.size, 0); sh.paste(m.point(lambda v: int(v * shadow)), (pad, pad + lift))
    sh = sh.filter(ImageFilter.GaussianBlur(24))
    out.paste(Image.new("RGBA", out.size, (10, 0, 2, 255)), (0, 0), sh)
    f = face.convert("RGBA"); f.putalpha(m)
    out.alpha_composite(f, (pad, pad))
    return out


def gold_frame(d, w, h, inset=26):
    d.rectangle((inset, inset, w - inset, h - inset), outline=GOLD, width=4)
    d.rectangle((inset + 12, inset + 12, w - inset - 12, h - inset - 12), outline=GOLD, width=2)


def divider(d, cx, y, half=120):
    d.line((cx - half, y, cx - 22, y), fill=GOLD, width=3); d.line((cx + 22, y, cx + half, y), fill=GOLD, width=3)
    d.polygon([(cx, y - 11), (cx + 11, y), (cx, y + 11), (cx - 11, y)], fill=GOLD)


def face_photo(photo, verse, ref, size=(760, 1070)):
    """Cartinha: foto de enfeite em moldura dourada, versículo e referência."""
    w, h = size
    im = noise_paper(w, h); d = ImageDraw.Draw(im)
    gold_frame(d, w, h)
    pw, ph = w - 140, int(h * 0.50)
    im.paste(photo.resize((pw, ph), Image.LANCZOS), (70, 80))
    d.rectangle((70, 80, 70 + pw, 80 + ph), outline=GOLD, width=5)
    y0 = 80 + ph + 52
    divider(d, w // 2, y0)
    f = font(LORAI, 58, "Bold Italic")
    lines = wrap(d, verse, f, w - 150)
    lh = int(58 * 1.22); ty = y0 + 50
    for i, s in enumerate(lines):
        d.text((w // 2, ty + i * lh), s, font=f, fill=WINE, anchor="mt")
    d.text((w // 2, h - 92), ref.upper(), font=font(POPM, 30), fill=(168, 122, 36), anchor="mm")
    return im


def cover_face(photo, phrase, size):
    w, h = size
    im = photo.resize(size, Image.LANCZOS).convert("RGB")
    ov = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(h // 2, h):  # degradê escuro embaixo para o texto
        a = int(200 * ((y - h // 2) / (h / 2)) ** 1.6)
        d.line((0, y, w, y), fill=(30, 2, 6, a))
    im = Image.alpha_composite(im.convert("RGBA"), ov)
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, w - 18, h - 18), outline=GOLD + (255,), width=4)
    d.rectangle((30, 30, w - 30, h - 30), outline=GOLD + (255,), width=2)
    f = font(LORA, 78, "Bold")
    d.text((w // 2, h - 150), phrase, font=f, fill=WHITE, anchor="mm", stroke_width=3, stroke_fill=(50, 4, 10))
    divider(d, w // 2, h - 84, 90)
    return im.convert("RGB")


def inside_right(verse, ref, size):
    w, h = size
    im = noise_paper(w, h); d = ImageDraw.Draw(im)
    gold_frame(d, w, h, 20)
    f = font(LORAI, 66, "Bold Italic")
    lines = wrap(d, verse, f, w - 120)
    lh = int(66 * 1.25); total = lh * len(lines)
    y = h // 2 - total // 2 - 30
    divider(d, w // 2, y - 70, 100)
    for i, s in enumerate(lines):
        d.text((w // 2, y + i * lh), s, font=f, fill=WINE, anchor="mt")
    divider(d, w // 2, y + total + 36, 100)
    d.text((w // 2, y + total + 100), ref.upper(), font=font(POPM, 30), fill=(168, 122, 36), anchor="mm")
    return im


def inside_left(size):
    w, h = size
    im = noise_paper(w, h); d = ImageDraw.Draw(im)
    gold_frame(d, w, h, 20)
    d.text((w // 2, h // 2 - 20), "Feliz Natal", font=font(LORAI, 84, "Bold Italic"), fill=(168, 122, 36), anchor="mm")
    divider(d, w // 2, h // 2 + 60, 110)
    return im


# ---------- colar ----------
def put(img, spr, cx, cy, angle=0.0, scale=1.0, alpha=1.0):
    s = spr
    if scale != 1.0:
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BICUBIC)
    if angle:
        s = s.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        s = s.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)), s)


def pill(img, s, cx, cy, size=54, fill=GOLD, fg=(60, 8, 14), pad=(44, 22), f=None, alpha=1.0):
    f = f or font(POP, size)
    d0 = ImageDraw.Draw(img)
    tw = d0.textlength(s, font=f)
    w, h = int(tw + pad[0] * 2), int(size * 1.0 + pad[1] * 2)
    lay = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sh = Image.new("L", lay.size, 0); ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + w, 40 + h), h // 2, fill=120)
    lay.paste(Image.new("RGBA", lay.size, (10, 0, 2, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), h // 2, fill=fill + (255,))
    d.text((30 + w // 2, 30 + h // 2 + 1), s, font=f, fill=fg, anchor="mm")
    if alpha < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)


# ---------- cena ----------
class Scene:
    def __init__(self, clips, run):
        fala = json.loads((run / "voz" / "fala.json").read_text(encoding="utf-8"))
        self.P = {p["id"]: (p["start"] + T0, p["end"] + T0) for p in fala["phrases"]}
        self.phrases = [{**p, "start": p["start"] + T0, "end": p["end"] + T0} for p in fala["phrases"]]
        self.words = am.word_events(self.phrases)
        self.total = self.P["l5"][1] + TAIL
        # fotos de enfeites reais (Mixkit) dentro das cartinhas
        ph = {
            "bauble": still(clips, "mk24651.mp4", 6, (80, 121, 720, 668), (620, 530)),
            "heart": still(clips, "mk15927.mp4", 8, (255, 143, 855, 656), (620, 530)),
            "candle": still(clips, "mk13980.mp4", 5, (53, 173, 693, 720), (620, 530)),
            "gold": still(clips, "mk13207.mp4", 10, (267, 36, 1067, 720), (620, 530)),
            "orn": still(clips, "mk17161.mp4", 6, (80, 0, 720, 547), (620, 530)),
        }
        CW, CH = 760, 1070
        self.cards = [sprite(face_photo(ph["orn"], "Glória a Deus nas alturas, e paz na terra.", "Lucas 2:14")),
                      sprite(face_photo(ph["heart"], "Deus é amor.", "1 João 4:8")),
                      sprite(face_photo(ph["candle"], "O Senhor te abençoe e te guarde.", "Números 6:24")),
                      sprite(face_photo(ph["gold"], "Deus conosco.", "Mateus 1:23"))]
        self.faces = [face_photo(ph["orn"], "Glória a Deus nas alturas, e paz na terra.", "Lucas 2:14"),
                      face_photo(ph["heart"], "Deus é amor.", "1 João 4:8"),
                      face_photo(ph["candle"], "O Senhor te abençoe e te guarde.", "Números 6:24"),
                      face_photo(ph["gold"], "Deus conosco.", "Mateus 1:23")]
        # cartão dobrável: capa (foto + frase), páginas de dentro
        self.PW, self.PH = 520, 740
        cov = still(clips, "mk24651.mp4", 11, (150, 40, 150 + 405, 40 + 576), (self.PW, self.PH))
        self.cover = sprite(cover_face(cov, "Deus é amor", (self.PW, self.PH)), radius=10, pad=60, shadow=0.5, lift=20)
        self.in_r = inside_right("Porque um menino nos nasceu, um filho se nos deu.", "Isaías 9:6", (self.PW, self.PH))
        self.in_l = inside_left((self.PW, self.PH))
        self.pad = 60
        self.sheet = self.make_sheet()

    def word_t(self, phrase_idx, token):
        for e in self.words:
            if e["phrase"] == phrase_idx and e["word"].strip(".,;:!?").lower() == token.lower():
                return e["start"]
        raise KeyError(token)

    def make_sheet(self):
        """Folha A4 com 4 cartinhas e linhas de corte."""
        w, h = 640, 905
        im = Image.new("RGB", (w, h), (252, 252, 250)); d = ImageDraw.Draw(im)
        mw, mh = 268, 378
        self.cells = []
        for i in range(4):
            x = 30 + (i % 2) * (mw + 44) + 0; y = 40 + (i // 2) * (mh + 60) + 0
            fc = self.faces[i].resize((mw, mh), Image.LANCZOS); im.paste(fc, (x, y)); self.cells.append((x, y, mw, mh))
        return im

    def sheet_sprite(self, color=1.0, wipe=1.0, cut=0.0):
        im = self.sheet.copy()
        if color < 1.0 or wipe < 1.0:
            g = im.convert("L").convert("RGB")
            if wipe < 1.0:  # a "impressão" desce pela folha, revelando as cores
                y = int(im.height * wipe)
                mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rectangle((0, 0, im.width, y), fill=255)
                g.paste(im, (0, 0), mask)
                d = ImageDraw.Draw(g); d.line((0, y, im.width, y), fill=(255, 196, 80), width=5)
            im = g
        d = ImageDraw.Draw(im)
        if cut > 0:  # linhas de corte pontilhadas se desenhando
            n = 0
            for (x, y, mw, mh) in self.cells:
                x0, y0, x1, y1 = x - 14, y - 14, x + mw + 14, y + mh + 14
                perim = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
                total = 2 * ((x1 - x0) + (y1 - y0)); drawn = total * cut; acc = 0
                for (ax, ay), (bx, by) in perim:
                    L = abs(bx - ax) + abs(by - ay)
                    seg = min(max(drawn - acc, 0), L); acc += L
                    if seg <= 0: continue
                    for k in range(0, int(seg), 22):
                        e = min(k + 12, seg); fx = lambda p: (ax + (bx - ax) * p / L, ay + (by - ay) * p / L)
                        d.line((*fx(k), *fx(e)), fill=(200, 30, 50), width=4)
        return sprite(im, radius=6, pad=60, shadow=0.5, lift=22)

    # ----- quadro -----
    def draw(self, img, t):
        P = self.P
        l1s, l1e = P["l1"]; l2s, l2e = P["l2"]; l3s, l3e = P["l3"]; l4s, l4e = P["l4"]; l5s, l5e = P["l5"]
        PW, PH, pad = self.PW, self.PH, self.pad
        cy = 900
        # ---------- cena 1 e 2: cartão dobrável ----------
        open_a = self.word_t(0, "acontece") + 0.1          # abre ao falar "acontece quando você abre"
        close_a = self.word_t(1, "fora") - 0.15            # "por fora": fecha
        reopen_a = self.word_t(1, "dentro") - 0.2          # "por dentro": abre de novo
        gone = l3s - 0.55
        if t < gone + 0.65:
            # entrada girando
            e = ease_back(prog(t, 0.1, 1.15))
            fall = ease_out(prog(t, 0.1, 1.0))
            ang = 540 * (1 - ease_out(prog(t, 0.1, 1.15)))
            sc = 0.55 + 0.45 * ease_out(prog(t, 0.1, 0.9))
            theta = 0.0
            th = 180 * ease_io(prog(t, open_a, 1.25))
            if t >= close_a:
                th = 180 * (1 - ease_io(prog(t, close_a, 0.8)))
            if t >= reopen_a:
                th = 180 * ease_io(prog(t, reopen_a, 1.1))
            theta = th
            bob = math.sin(t * 2.2) * 5 if t > 1.3 else 0
            y = -450 + (cy + bob + 450) * fall
            if t < 1.35:
                # voando e girando
                put(img, self.cover, 540 + (1 - e) * 0, y, angle=ang, scale=sc)
            else:
                hx = 540 - PW / 2 + (PW / 2) * ease_io(clamp01(theta / 180.0)) if theta > 0 else 540 - PW / 2
                # exit
                ex = ease_io(prog(t, gone, 0.6))
                oy = cy + bob + ex * 1400
                self.draw_card(img, hx, oy, theta, t)
        # ---------- cena 3: leque ----------
        if t >= l3s - 0.05 and t < l4s + 0.6:
            self.draw_fan(img, t, l3s, l4s)
        # ---------- cena 4: folha ----------
        if t >= l4s - 0.2 and t < l5s - 0.35:
            self.draw_sheet(img, t, l4s, l5s)
        # ---------- cena 5: botão ----------
        if t >= l5s - 0.35:
            self.draw_cta(img, t, l5s)
        # ---------- títulos ----------
        if t < l2s - 0.1:
            head(img, [("Cartinhas de Natal", WHITE, 96), ("com Mensagens de Fé", GOLD, 84)], 215, ease_out(prog(t, 0.5, 0.6)))
        elif t < l3s - 0.1:
            head(img, [("CARTÃO", GOLD, 112), ("DOBRÁVEL DE FÉ", WHITE, 92)], 215, ease_out(prog(t, l2s, 0.5)))
        elif t < l4s - 0.2:
            a = ease_out(prog(t, l3s + 0.75, 0.4))
            head(img, [("140 CARTINHAS", GOLD, 104)], 215, a)
            pill(img, "por R$ 10", W // 2, 405 + int((1 - a) * 20), size=66, fill=WHITE, fg=WINE, pad=(52, 20), alpha=a)
        elif t < l5s - 0.2:
            labels = [("RECEBE O PDF", self.word_t(3, "recebe")), ("IMPRIME", self.word_t(3, "imprime")),
                      ("RECORTA", self.word_t(3, "recorta")), ("ENTREGA", self.word_t(3, "entrega"))]
            cur = [i for i, (_, ts) in enumerate(labels) if t >= ts - 0.15]
            if cur:
                i = cur[-1]; lab, ts = labels[i]
                a = ease_out(prog(t, ts - 0.15, 0.3))
                head(img, [(f"{i + 1}", GOLD, 150), (lab, WHITE, 86)], 200, a)
        else:
            a = ease_out(prog(t, l5s, 0.5))
            head(img, [("Dá tempo antes", WHITE, 84), ("do Natal", GOLD, 100)], 215, a)

    def draw_card(self, img, hx, cy, theta, t):
        """Cartão que abre: capa gira em torno da lombada (hx)."""
        PW, PH, pad = self.PW, self.PH, self.pad
        top = cy - PH / 2
        # página direita (mensagem), só aparece à medida que a capa sai
        if theta > 1:
            r = sprite(self.in_r, radius=8, pad=pad, shadow=0.45, lift=16)
            img.paste(r, (int(hx - pad), int(top - pad)), r)
        # capa
        c = math.cos(math.radians(theta))
        w = int(PW * abs(c))
        if w < 3:
            return
        sy = 1 - 0.06 * math.sin(math.radians(theta))
        h = int(PH * sy)
        if theta < 90:
            face = self.cover.crop((pad, pad, pad + PW, pad + PH)).convert("RGB")
            x0 = hx
        else:
            face = self.in_l; x0 = hx - w
        face = face.resize((w, h), Image.BICUBIC)
        shade = 1.0 - 0.45 * math.sin(math.radians(theta)) ** 2
        face = face.point(lambda v: int(v * shade))
        spr = sprite(face, radius=6, pad=40, shadow=0.45, lift=18)
        img.paste(spr, (int(x0 - 40), int(cy - h / 2 - 40)), spr)
        if theta < 1:   # capa fechada = sprite completo (com sombra e brilho)
            put(img, self.cover, hx + PW / 2, cy)

    def draw_fan(self, img, t, l3s, l4s):
        angs = [-17, -6, 6, 17]; xs = [-190, -65, 65, 190]
        idx_t = [self.word_t(2, "ceia"), self.word_t(2, "igreja"), self.word_t(2, "trabalho")]
        order = [0, 1, 2, 3]
        hi = -1
        for k, ts in enumerate(idx_t):
            if t >= ts - 0.1: hi = k
        exit_p = ease_io(prog(t, l4s - 0.55, 0.55))
        ex = exit_p
        for i in order:
            st = l3s + 0.14 * i
            p = ease_back(prog(t, st, 0.8)); fall = ease_out(prog(t, st, 0.7))
            y = -500 + (880 + 500) * fall
            if hi == i:
                continue
            put(img, self.cards[i], 540 + xs[i] * 0.98, y + ex * 1500, angle=angs[i] * (0.4 + 0.6 * p), scale=0.5)
        if hi >= 0:
            k = hi
            pul = ease_back(prog(t, idx_t[k] - 0.1, 0.5))
            put(img, self.cards[k], 540 + xs[k] * 0.55, 880 - 40 * pul + ex * 1500, angle=angs[k] * 0.35, scale=0.5 + 0.2 * pul)
        # chips de uso
        chips = ["NA CEIA", "NA IGREJA", "NO TRABALHO"]
        if hi >= 0 and ex < 0.2:
            pill(img, chips[hi], W // 2, 1400, size=58, fill=GOLD, fg=(60, 8, 14), pad=(52, 22), alpha=ease_out(prog(t, idx_t[hi] - 0.1, 0.25)))

    def draw_sheet(self, img, t, l4s, l5s):
        a_in = ease_out(prog(t, l4s - 0.15, 0.6))
        t_imp = self.word_t(3, "imprime"); t_cut = self.word_t(3, "recorta"); t_ent = self.word_t(3, "entrega")
        wipe = prog(t, t_imp, 0.9) if t >= t_imp else 0.0
        cut = prog(t, t_cut, 0.9) if t >= t_cut else 0.0
        out = ease_io(prog(t, l5s - 0.1, 0.7))
        y = 900 + (1 - a_in) * 1300 + out * -1400 * 0
        if t < t_imp:
            spr = self.sheet_sprite(color=0.0, wipe=0.0)
        else:
            spr = self.sheet_sprite(color=1.0, wipe=min(wipe, 1.0), cut=cut)
        sc = 0.92
        if t >= t_ent:
            # entrega: as cartinhas saem da folha e se espalham
            p = ease_out(prog(t, t_ent, 0.9))
            put(img, spr, 540, y, scale=sc * (1 - 0.15 * p), alpha=1 - 0.65 * p)
            for i, (x, yy, mw, mh) in enumerate(self.cells):
                cx = 540 + (x + mw / 2 - 320) * sc; cyy = y + (yy + mh / 2 - 452) * sc
                tx = 540 + [-190, -65, 65, 190][i]; ty = 880
                put(img, self.cards[i], cx + (tx - cx) * p, cyy + (ty - cyy) * p - math.sin(p * math.pi) * 80, angle=[-17, -6, 6, 17][i] * p, scale=(0.30 + 0.20 * p))
        else:
            sh = 1 + (0.012 if (t_imp <= t < t_imp + 0.9) else 0) * math.sin(t * 60)
            put(img, spr, 540, y, scale=sc * sh)

    def draw_cta(self, img, t, l5s):
        a = ease_out(prog(t, l5s - 0.2, 0.6))
        # cartinhas em leque pequeno no alto
        angs = [-17, -6, 6, 17]; xs = [-190, -65, 65, 190]
        rise = ease_out(prog(t, l5s - 0.35, 0.8))
        for i in range(4):
            put(img, self.cards[i], 540 + xs[i] * (1 - 0.22 * rise), 880 - 120 * rise + math.sin(t * 2 + i) * 4 * rise, angle=angs[i], scale=0.5 - 0.04 * rise)
        pulse = 1 + 0.06 * (0.5 + 0.5 * math.sin((t - l5s) * 7.5))
        if a > 0:
            lay = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
            tmp = Image.new("RGB", (W, 400), (0, 0, 0))
            bw, bh = 760, 150
            btn = Image.new("RGBA", (bw + 80, bh + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(btn)
            sh = Image.new("L", btn.size, 0); ImageDraw.Draw(sh).rounded_rectangle((40, 54, 40 + bw, 54 + bh), 75, fill=150)
            btn.paste(Image.new("RGBA", btn.size, (10, 0, 2, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
            grad = Image.new("RGBA", (bw, bh)); g = ImageDraw.Draw(grad)
            for yy in range(bh):
                k = yy / bh; g.line((0, yy, bw, yy), fill=(int(232 - 30 * k), int(190 - 40 * k), int(88 - 30 * k), 255))
            m = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, bh - 1), 75, fill=255)
            btn.paste(grad, (40, 40), m)
            d.text((40 + bw // 2, 40 + bh // 2 + 2), "ENVIAR MENSAGEM", font=font(POP, 60), fill=(70, 8, 16), anchor="mm")
            put(img, btn, 540, 1210 + (1 - a) * 80, scale=pulse, alpha=a)
            pill(img, "SÓ PAGUE DEPOIS DE RECEBER", 540, 1370, size=36, fill=(40, 4, 10), fg=GOLD, pad=(40, 18), alpha=a)
            ImageDraw.Draw(img)


# ---------- legenda (ASS) ----------
HOT = {"abre", "papel", "cartão", "dobrável", "fé", "140", "r$", "10", "ceia", "igreja", "trabalho", "pdf", "whatsapp", "entrega", "pague", "depois", "receber", "mensagem"}


def captions(scene, path):
    def ts(s):
        h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
        return f"{h}:{m:02d}:{sec:05.2f}"
    gold = "&H004AA6D4"
    head_ = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
             f"Style: Norm,Poppins,112,&H00FFFFFF,&H00FFFFFF,&H00180408,&H00000000,-1,0,0,0,100,100,0,0,1,10,3,2,40,40,235,1\n"
             f"Style: Hot,Poppins,124,{gold},{gold},&H00180408,&H00000000,-1,0,0,0,100,100,0,0,1,10,3,2,40,40,235,1\n\n"
             "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lines = []
    gs = am.groups(scene.words)
    for gi, g in enumerate(gs):
        end = g[-1]['end'] + 0.08
        if gi + 1 < len(gs): end = min(end, gs[gi + 1][0]['start'])
        hot = any(w["word"].strip(".,;:!?").lower() in HOT for w in g)
        txt = " ".join(w["word"] for w in g).upper()
        lines.append(f"Dialogue: 0,{ts(g[0]['start'])},{ts(end)},{'Hot' if hot else 'Norm'},,0,0,0,,{txt}")
    path.write_text(head_ + "\n".join(lines) + "\n", encoding="utf-8")


# ---------- música (caixa de música sintética, melodia Noite Feliz, domínio público) ----------
def music(path, dur):
    sr = 44100
    n = int(dur * sr); y = np.zeros(n, np.float32)
    # 6/8 em sol maior; colcheia = 0.42 s
    N = {"G4": 392.0, "A4": 440.0, "B4": 493.88, "C5": 523.25, "D5": 587.33, "E4": 329.63, "E5": 659.25, "G5": 783.99, "D4": 293.66, "F#4": 369.99}
    mel = [("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6), ("D5", 4), ("D5", 2), ("B4", 6), ("C5", 4), ("C5", 2), ("G4", 6),
           ("A4", 4), ("A4", 2), ("C5", 3), ("B4", 1), ("A4", 2), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6), ("A4", 4), ("A4", 2), ("C5", 3), ("B4", 1), ("A4", 2),
           ("G4", 3), ("A4", 1), ("G4", 2), ("D5", 4), ("D5", 2), ("F#4", 3), ("D5", 3), ("B4", 3), ("G4", 3), ("D5", 12)]
    step = 0.42; t = 0.3
    for note, len8 in mel:
        f = N.get(note, 392.0)
        if t >= dur - 0.5: break
        l = int(1.8 * sr); tt = np.arange(l) / sr
        tone = (np.sin(2 * np.pi * f * tt) + 0.45 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 5) + 0.2 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 9)) * np.exp(-tt * 2.6)
        i = int(t * sr); j = min(i + l, n); y[i:j] += (tone[:j - i] * 0.22).astype(np.float32)
        t += len8 * step
    # base suave: acorde sustentado
    tt = np.arange(n) / sr
    pad = sum(np.sin(2 * np.pi * f * tt) for f in (98.0, 146.83, 196.0)) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 6))
    y += pad.astype(np.float32)
    fade = np.minimum(1, np.minimum(tt / 1.0, (dur - tt) / 1.5)).astype(np.float32)
    y *= fade
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())


def main(clips, out_dir, only=None):
    run = Path(out_dir); scene = Scene(Path(clips), run)
    if only:
        bgf = lambda t: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(run / "bg.mp4"), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(H, W, 3)
        for t in only:
            img = Image.fromarray(bgf(min(t, 23.5))).convert("RGB"); scene.draw(img, t)
            img.save(run / f"quadro_{t:05.2f}.png"); print("quadro", t)
        return
    dur = scene.total
    captions(scene, run / "legenda.ass"); music(run / "musica.wav", dur)
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(run / "bg.mp4"), "-t", f"{dur:.3f}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    silent = run / "mudo.mp4"
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    n = int(dur * FPS)
    for k in range(n):
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        img = Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1).copy()
        scene.draw(img, k / FPS)
        wr.stdin.write(img.tobytes())
        if k % 90 == 0: print("quadro", k, "/", n, flush=True)
    wr.stdin.close(); wr.wait(); rd.stdout.close()
    am.PRONTOS.mkdir(parents=True, exist_ok=True)
    out = am.PRONTOS / "criativo_cartinhas.mp4"
    fc = (f"[1:a]adelay={int(T0 * 1000)}|{int(T0 * 1000)},apad=whole_dur={dur:.2f}[v];[2:a]volume=0.55[m];[v][m]amix=inputs=2:normalize=0:duration=first,"
          f"loudnorm=I=-15:TP=-1.5:LRA=9[a];[0:v]subtitles={run / 'legenda.ass'}:fontsdir={ROOT / 'fonts'}[vv]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(run / "voz" / "voz.mp3"), "-i", str(run / "musica.wav"), "-filter_complex", fc,
                    "-map", "[vv]", "-map", "[a]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
    leve = am.PRONTOS / "criativo_cartinhas_leve.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "medium", "-crf", "27", "-maxrate", "2000k", "-bufsize", "4000k",
                    "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", str(leve)], check=True)
    print(out, f"{dur:.1f}s"); print(leve)


if __name__ == "__main__":
    only = [float(x) for x in sys.argv[4:]] if len(sys.argv) > 3 and sys.argv[3] == "quadros" else None
    main(sys.argv[1], sys.argv[2], only)
