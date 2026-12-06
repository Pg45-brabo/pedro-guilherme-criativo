"""Legendas em espanhol para o criativo BR da Nutri Júlia (720x1280).
Uso: python scripts/legendar_es.py original.mp4 saida.mp4 [audio_es.wav]
Borra a faixa das legendas antigas, redesenha a caixa de pergunta e escreve
as legendas em espanhol. Texto aprovado: os trechos de promessa de saúde foram
suavizados (sem quilos, sem "fígado recuperado", sem Monjaro). A dublagem deve
usar exatamente o texto de G, nos mesmos tempos.
"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
SRC, OUT = sys.argv[1], sys.argv[2]
AUDIO = sys.argv[3] if len(sys.argv) > 3 else SRC  # opcional: faixa dublada em espanhol
W, H, FPS = 720, 1280, 30
FB = str(Path(__file__).resolve().parent.parent / "fonts" / "Poppins-Bold.ttf")
FM = str(Path(__file__).resolve().parent.parent / "fonts" / "Poppins-Medium.ttf")
YEL = (255, 238, 0); WHITE = (255, 255, 255)
G = [  # (início, fim, linhas)
(7.8,8.2,["ME SIENTO"]),(8.2,8.8,["MÁS LIGERA"]),(9.0,10.0,["EN POCAS SEMANAS"]),(10.0,11.0,["MI ROPA","ME QUEDA MEJOR"]),
(11.4,12.3,["MI ENERGÍA","VOLVIÓ"]),(12.4,13.0,["Y EN EL CHEQUEO"]),(13.0,13.8,["DE CONTROL","EL"]),(13.8,14.0,["MÉDICO DIJO"]),
(14.0,15.0,["QUE VOY"]),(15.0,15.8,["MUY BIEN"]),(15.8,16.4,["SEA LO"]),(16.4,16.8,["QUE ESTÉS"]),(16.8,17.1,["HACIENDO"]),
(17.2,17.6,["SIGUE ASÍ"]),(17.6,18.2,["Y ASÍ COMO"]),(18.2,19.2,["LA NUTRI JÚLIA"]),(19.2,19.7,["BENDIJO","MI VIDA"]),
(19.8,20.4,["QUIERO"]),(20.4,21.5,["ENVIARTE ESTAS","RECETAS"]),(21.8,22.6,["SIN QUE TENGAS"]),(22.6,23.4,["QUE PAGAR NADA"]),
(23.4,23.7,["PARA RECIBIRLAS"]),(24.2,24.8,["SOLO TOCA EL"]),(24.8,25.6,["BOTÓN AQUÍ ABAJO"]),(25.6,26.0,["Y TE"]),
(26.0,26.8,["ENVÍO TODO POR"]),(26.8,27.1,["WHATSAPP"]),(27.4,28.0,["Y DE REGALO"]),(28.0,28.4,["TAMBIÉN TE VOY"]),
(28.4,29.0,["A ENVIAR LOS"]),(29.0,30.2,["CINCUENTA SHOTS","MATUTINOS"]),(30.2,30.6,["QUE SON MI"]),(30.6,32.0,["RITUAL","VERDE NATURAL"]),
(32.0,32.6,["QUE ME"]),(32.6,33.4,["AYUDÓ A CAMBIAR"]),(33.4,33.7,["MIS HÁBITOS"]),(33.8,34.8,["Y VARIAS RECETAS"]),
(34.8,35.4,["DE DULCES QUE"]),(35.4,35.8,["PUEDES COMER"]),(35.8,36.6,["SIN PREOCUPACIÓN"]),(36.6,37.2,["TODO ESTO"]),
(37.2,38.2,["GRATIS POR WHATSAPP"]),(38.6,39.4,["AHORA MISMO"]),(39.4,40.0,["SI DESPUÉS DE"]),(40.0,40.5,["RECIBIRLO"]),
(40.6,41.4,["SIENTES EN EL"]),(41.4,41.8,["CORAZÓN QUE TE"]),(41.8,42.1,["AYUDÓ"]),(42.2,43.0,["QUE HIZO LA DIFERENCIA"]),
(43.0,43.2,["EN TU VIDA"]),(43.2,43.8,["PUEDES HACER"]),(43.8,45.0,["UNA CONTRIBUCIÓN","SIMBÓLICA"]),(47.4,48.0,["A LLEGAR A"]),
(48.0,48.8,["MÁS PERSONAS QUE"]),(48.8,49.2,["LO NECESITAN"]),(49.8,50.6,["PERO EL ACCESO"]),(50.6,51.0,["ES AHORA"]),
(51.0,51.8,["ES GRATIS"]),(52.2,53.0,["Y PUEDE CAMBIAR"]),(53.0,53.4,["TU RUTINA"]),(53.8,54.8,["CORRE Y TOCA"]),
(54.8,55.4,["EL BOTÓN AQUÍ"]),(55.4,55.6,["ABAJO"]),
]
BAND = (0, 760, W, 1050)
MASK = Image.new("L", (W, 290), 0); ImageDraw.Draw(MASK).rectangle((0, 22, W, 268), fill=255); MASK = MASK.filter(ImageFilter.GaussianBlur(12))
f_cap = ImageFont.truetype(FB, 44)

def caption(img, t0, t1, lines, t):
    words = [w for l in lines for w in l.split()]
    k = min(len(words) - 1, int((t - t0) / max(t1 - t0, 0.01) * len(words)))
    d = ImageDraw.Draw(img); lh = 50
    tot = lh * len(lines); y = 878 - tot / 2
    i = 0
    for l in lines:
        ws = l.split(); sp = d.textlength(" ", font=f_cap)
        wl = sum(d.textlength(w, font=f_cap) for w in ws) + sp * (len(ws) - 1)
        x = (W - wl) / 2
        for w in ws:
            d.text((x + 2, y + 3), w, font=f_cap, fill=(0, 0, 0), stroke_width=5, stroke_fill=(0, 0, 0))
            d.text((x, y), w, font=f_cap, fill=YEL if i == k else WHITE, stroke_width=4, stroke_fill=(0, 0, 0))
            x += d.textlength(w, font=f_cap) + sp; i += 1
        y += lh

def question_box(img):
    d = ImageDraw.Draw(img)
    x0, x1, y0, ym, y1 = 112, 608, 726, 808, 942
    d.rounded_rectangle((x0, y0, x1, y1), 22, fill=WHITE)
    d.rounded_rectangle((x0, y0, x1, ym + 20), 22, fill=(0, 0, 0)); d.rectangle((x0, ym, x1, ym + 22), fill=WHITE)
    fh = ImageFont.truetype(FM, 31); s = "Haz una pregunta"
    d.text(((x0 + x1 - d.textlength(s, font=fh)) / 2, y0 + 20), s, font=fh, fill=WHITE)
    fq = ImageFont.truetype(FB, 31)
    for j, s in enumerate(["¿Qué recetas usaste para", "cuidar tu hígado?"]):
        d.text(((x0 + x1 - d.textlength(s, font=fq)) / 2, ym + 18 + j * 42), s, font=fq, fill=(0, 0, 0))

rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", AUDIO,
                       "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy" if AUDIO == SRC else "aac",
                       "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
n = 0
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = n / FPS; img = Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1).copy()
    if t < 7.8:
        question_box(img)
    else:
        g = next((g for g in G if g[0] - 0.05 <= t < g[1] + 0.05), None)
        # borra a faixa sempre que havia legenda original por perto
        if g or any(a - 0.15 <= t < b + 0.25 for a, b, _ in G):
            band = img.crop(BAND).filter(ImageFilter.GaussianBlur(20))
            img.paste(band, BAND[:2], MASK)
        if g: caption(img, g[0], g[1], g[2], t)
    wr.stdin.write(img.tobytes()); n += 1
wr.stdin.close(); wr.wait(); print("frames", n)
