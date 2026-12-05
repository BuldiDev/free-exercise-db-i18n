import subprocess, os, numpy as np
from PIL import Image, ImageDraw
G=["abdominals","abductors","adductors","biceps","calves","chest","forearms","glutes","hamstrings","lats","lower back","middle back","neck","quadriceps","shoulders","traps","triceps"]
for g in G:
    n=g.replace(" ","_")
    subprocess.run(["python3","-I","scripts/3d/zones.py",g,f"out/shots/s_{n}"],capture_output=True)
    subprocess.run(["python3","-I","scripts/3d/zones.py",g,f"out/shots/f_{n}"],capture_output=True,env={**os.environ,"FLAT":"1"})
    out=[]
    for v in("front","back"):
        s=np.asarray(Image.open(f"out/shots/s_{n}_{v}.png").convert("RGB")).astype(float)/255
        f=np.asarray(Image.open(f"out/shots/f_{n}_{v}.png").convert("RGB")).astype(float)/255
        L=s.mean(2,keepdims=True); bg=(f.min(2,keepdims=True)>0.99)
        m=np.clip((f[...,0:1]-f[...,2:3]-0.03)/0.55,0,1)
        sh=np.clip(1.0+0.45*(L-0.62),0.85,1.15)
        white=np.clip(L*1.25+0.12,0,1)*np.ones(3)
        hot=np.clip(np.array([1.0,0.58,0.1])*sh,0,1)
        o=np.where(bg,1.0,white*(1-m)+hot*m)
        out.append(Image.fromarray((o*255).astype('uint8')))
    c=Image.new('RGB',(1200,960),'white'); c.paste(out[0],(0,60)); c.paste(out[1],(600,60))
    ImageDraw.Draw(c).text((20,20),g.upper()+"  (davanti / dietro)",fill=(0,0,0))
    c.save(f"out/shots/{n}.png")
    for v in("front","back"):
        for p in("s","f"): os.remove(f"out/shots/{p}_{n}_{v}.png")
