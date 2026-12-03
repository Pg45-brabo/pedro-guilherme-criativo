"""Apaga a legenda queimada (laranja com contorno escuro) do criativo original 360x640, quadro a quadro (OpenCV inpaint).
Uso: python scripts/ad_limpar_legenda.py original.mp4 original_clean.mp4 [y0 y1]
y0/y1: faixa vertical (em pixels do vídeo 360x640) onde a legenda queimada aparece; padrão 425 497.
Serve para legenda laranja com contorno escuro; para outro estilo, ajuste as cores em mask().
"""
import cv2,numpy as np
def mask(im, y0=425, y1=497):
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
    fill=((h<=16)&(s>=120)&(s<=215)&(v>=238)).astype(np.uint8)
    dark=(v<75).astype(np.uint8)
    near=cv2.dilate(dark,np.ones((5,5),np.uint8))
    seed=fill&near
    seed[:y0]=0; seed[y1:]=0
    n,lab,st,_=cv2.connectedComponentsWithStats(seed,connectivity=8)
    good=np.zeros_like(seed)
    for i in range(1,n):
        if st[i,cv2.CC_STAT_AREA]>=10: good[lab==i]=1
    if good.sum()<60: return None
    ys,xs=np.nonzero(good)
    wy0,wy1=max(ys.min()-8,0),ys.max()+8
    win=np.zeros_like(fill); win[wy0:wy1,:]=fill[wy0:wy1,:]
    # liga letras da mesma palavra (lacunas até ~30 px) e fica com o bloco que contém a semente
    link=cv2.dilate(win,cv2.getStructuringElement(cv2.MORPH_RECT,(41,3)))
    n2,lab2,_,_=cv2.connectedComponentsWithStats(link,connectivity=8)
    ids=set(lab2[good>0].tolist())-{0}
    blk=np.isin(lab2,list(ids)).astype(np.uint8)&(win>0)
    ys2,xs2=np.nonzero(blk)
    x0,x1,yy0,yy1=max(xs2.min()-12,0),xs2.max()+12,max(ys2.min()-12,0),ys2.max()+12
    box=np.zeros_like(fill); box[yy0:yy1,x0:x1]=1
    base=(fill&box)|good
    return cv2.dilate(base,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))&box


if __name__ == "__main__":
    import subprocess, sys
    src, dst = sys.argv[1], sys.argv[2]
    band = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (425, 497)
    w, h = 360, 640
    fps = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", src]).decode().strip()
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", fps, "-i", "-",
                           "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    n = hit = 0
    while True:
        buf = rd.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        im = np.frombuffer(buf, np.uint8).reshape(h, w, 3).copy()
        m = mask(im, *band)
        if m is not None:
            im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA); hit += 1
        wr.stdin.write(im.tobytes()); n += 1
    wr.stdin.close(); wr.wait()
    print(n, "quadros,", hit, "com legenda apagada")
