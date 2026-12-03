"""Ajuda para escolher e baixar clipes de um criativo.

  python scripts/ad_clips.py mixkit data/input/ads/<nome> 13091 8829 ...   baixa clipes do Mixkit (licença gratuita comercial) por id
  python scripts/ad_clips.py folha data/input/ads/<nome> [saida.png]        folha de contato (1 quadro a cada 2 s) de todos os .mp4 da pasta

Pexels e outras fontes: baixe o arquivo (a URL do vídeo aparece no navegador) e coloque na pasta; registre a origem em fontes_origem da receita.
YouTube costuma bloquear download pelo servidor; não use cookies nem contorno.
"""
import subprocess, sys
from pathlib import Path

from PIL import Image, ImageDraw


def mixkit(folder, ids):
    folder.mkdir(parents=True, exist_ok=True)
    for i in ids:
        out = folder / f"mk{i}.mp4"
        for q in ("1080", "720"):
            r = subprocess.run(["curl", "-sfL", "-o", str(out), f"https://assets.mixkit.co/videos/{i}/{i}-{q}.mp4"])
            if r.returncode == 0 and out.stat().st_size > 20000:
                print("ok", out.name, q); break
        else:
            out.unlink(missing_ok=True); print("falhou", i)


def folha(folder, saida):
    files = sorted(folder.glob("*.mp4"))
    tw, th, per = 108, 192, 8
    rows = []
    for f in files:
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]).decode())
        row = Image.new("RGB", (tw * per + 150, th), (20, 20, 20))
        ImageDraw.Draw(row).text((6, 6), f"{f.stem}\n{dur:.1f}s", fill=(255, 255, 255))
        for k in range(min(per, int(dur // 2) + 1)):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(k * 2), "-i", str(f), "-frames:v", "1", "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
            if raw:
                import io
                row.paste(Image.open(io.BytesIO(raw)), (150 + k * tw, 0))
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width, th * len(rows)))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, i * th))
    sheet.save(saida); print(saida, len(files), "clipes")


if __name__ == "__main__":
    cmd, folder = sys.argv[1], Path(sys.argv[2])
    if cmd == "mixkit":
        mixkit(folder, sys.argv[3:])
    elif cmd == "folha":
        folha(folder, sys.argv[3] if len(sys.argv) > 3 else "folha_clipes.png")
