#!/usr/bin/env python3
"""Cartão 'Up next' (modelo da Academy) animado, no lugar da animação branca do logo.
uso: python3 cartao_upnext.py CARD.png PASTA_AVISO PASTA_SAIDA   -> 121 PNG (quadros 0–120 do cartão final, 24 fps)
0–99: cartão inteiro, por cima do mp4. 100–120: a cortina preta entra; só a parte que ela ainda não cobriu (e a borda borrada dela) é redesenhada."""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); MP4=os.path.join(H,"template","Footage","endcard_pepperstone_1080p.mp4")
card,avd,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
C=np.asarray(Image.open(card).convert("RGB")).astype(float); BG=C[560,20].copy(); tinta=np.abs(C-BG).max(2)>24
def faixas(v,mn):
    r=[];s=None;z=0
    for i,k in enumerate(v):
        if k:
            if s is None:s=i
            e=i;z=0
        elif s is not None:
            z+=1
            if z>=mn:r.append((s,e+1));s=None
    if s is not None:r.append((s,e+1))
    return r
linhas=[(a+400,b+400) for a,b in faixas(tinta[400:].any(1),8)]
# linhas do título podem se tocar (descendentes); 'Up next' é a primeira, azul
pecas=[]
for k,(a,b) in enumerate(linhas):
    ws=faixas(tinta[a:b].any(0),20) if k else [(lambda f:(f[0][0],f[-1][1]))(faixas(tinta[a:b].any(0),200))]
    for x0,x1 in ws: pecas.append((a-6,b+6,x0-8,x1+8))
print("linhas",linhas,"| peças (Up next + palavras):",len(pecas))
limpo=C.copy(); limpo[395:]=BG
ease=lambda u:float(1-(1-min(1,max(0,u)))**4)
def quadro(n):
    t=n/24; f=limpo.copy()
    for k,(a,b,x0,x1) in enumerate(pecas):
        t0=.20 if k==0 else .38+.10*(k-1); e=ease((t-t0)/.45)
        if e<=0: continue
        cr=C[a:b,x0:x1]
        if e>=.999: f[a:b,x0:x1]=np.where(np.abs(cr-BG).max(2,keepdims=True)>0,cr,f[a:b,x0:x1]); continue
        d=int(round(54*(1-e))); p=24
        g=np.zeros((b-a+2*p,x1-x0+2*p,3))+BG; g[p:-p,p:-p]=cr; g=np.asarray(Image.fromarray(g.clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7*(1-e)))).astype(float)
        ya,yb,xa,xb=a-p+d,b+p+d,x0-p,x1+p; yb2=min(yb,1080); xa2=max(xa,0); xb2=min(xb,1920); g=g[:yb2-ya,xa2-xa:g.shape[1]-(xb-xb2)]
        f[ya:yb2,xa2:xb2]=f[ya:yb2,xa2:xb2]+(g-BG)*e
    return f.clip(0,255)
A=np.frombuffer(subprocess.run([os.environ.get("FFMPEG", "ffmpeg"),"-v","error","-i",MP4,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout,np.uint8).reshape(-1,1080,1920,3)
fim=Image.fromarray(A[174]).convert("RGBA"); fim.alpha_composite(Image.open(os.path.join(avd,"aviso_0174.png")).convert("RGBA")); fim=np.asarray(fim.convert("RGB")).astype(float)
SH=dict(zip(range(100,120),[-155,-153,-151,-140,-118,-98,-73,-58,-45,-35,-28,-21,-17,-12,-9,-6,-4,-3,-2,-1])); rows=list(range(210,255))+list(range(1000,1078))
base=quadro(99)
for n in range(121):
    o=np.zeros((1080,1920,4),np.uint8)
    if n<100: o[...,:3]=quadro(n) if n<60 else base; o[...,3]=int(round(255*min(1,(n+1)/5)))
    elif n<120:
        bg=np.median(A[n].astype(float)[rows],axis=0).mean(1); p=1-np.clip(bg/253,0,1); p[p>.985]=1; p[p<.015]=0; d=SH[n]; sh=np.zeros_like(fim); sh[:,:1920+d]=fim[:,-d:]; m=base*(1-p[None,:,None])+sh*p[None,:,None]; o[...,:3]=m.clip(0,255); o[:,p<1,3]=255
    Image.fromarray(o,"RGBA").save("%s/upnext_%04d.png"%(out,n),compress_level=3)
print(out)
