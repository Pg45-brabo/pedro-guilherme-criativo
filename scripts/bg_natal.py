"""Fundo de Natal 1080x1920 (vermelho escuro, neve dourada, bokeh e vela desfocada embaixo).

Uso: python scripts/bg_natal.py <pasta_clipes> <saida.mp4> [segundos]
Precisa dos clipes Mixkit mk18828 (poeira dourada), mk32935 (flocos dourados) e mk13980 (velas).
Baixe com: python scripts/ad_clips.py mixkit <pasta_clipes> 18828 32935 13980
"""
import subprocess, sys
from pathlib import Path

clips, out = Path(sys.argv[1]), Path(sys.argv[2])
dur = float(sys.argv[3]) if len(sys.argv) > 3 else 24
cover = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"
fc = (
    f"color=c=0x3a0a10:s=1080x1920:r=30:d={dur}[base];"
    f"[1:v]{cover},format=gbrp[dust];"
    f"[2:v]{cover},format=gbrp[flk];"
    f"gradients=s=1080x760:r=30:d={dur}:c0=black:c1=white:x0=0:y0=0:x1=0:y1=420:nb_colors=2,format=gbrp[grad];"
    f"[3:v]{cover},crop=1080:760:0:1160,gblur=sigma=26,eq=brightness=-0.12,format=gbrp[can0];"
    f"[can0][grad]blend=all_mode=multiply,pad=1080:1920:0:1160:black[can];"
    f"[base]format=gbrp[b0];"
    f"[b0][dust]blend=all_mode=screen:all_opacity=0.6[b1];"
    f"[b1][flk]blend=all_mode=screen:all_opacity=0.6[b2];"
    f"[b2][can]blend=all_mode=lighten:all_opacity=0.5,vignette=PI/5,format=yuv420p[v]"
)
cmd = ["ffmpeg", "-v", "error", "-y"]
for f in ("mk18828", "mk32935", "mk13980"):
    cmd += ["-stream_loop", "-1", "-t", str(dur), "-i", str(clips / f"{f}.mp4")]
cmd = cmd[:4] + ["-f", "lavfi", "-i", f"anullsrc=r=8000:cl=mono"] + cmd[4:]  # entrada 0 sem uso de vídeo
cmd += ["-filter_complex", fc.replace("[1:v]", "[1:v]").replace("[2:v]", "[2:v]"), "-map", "[v]", "-t", str(dur), "-an",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", str(out)]
subprocess.run(cmd, check=True)
print(out)
