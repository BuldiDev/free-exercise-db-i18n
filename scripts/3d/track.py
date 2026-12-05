import sys, json
from ultralytics import YOLO
from PIL import Image
m=YOLO("yolo11x-pose.pt")
NAMES=["nose","leye","reye","lear","rear","lsho","rsho","lelb","relb","lwri","rwri","lhip","rhip","lkne","rkne","lank","rank"]
R="exercises/"
out={}
for ex in sys.argv[1:]:
    out[ex]=[]
    for i in (0,1):
        p=f"{R}{ex}/{i}.jpg"
        r=m(p,verbose=False)[0]
        if r.keypoints is None or len(r.boxes)==0: out[ex].append(None); continue
        b=max(range(len(r.boxes)),key=lambda k:float(r.boxes.conf[k]))
        kp=r.keypoints.xy[b].tolist(); cf=r.keypoints.conf[b].tolist()
        out[ex].append({"size":Image.open(p).size,"kp":{n:[round(a,1),round(c,1),round(f,2)] for n,(a,c),f in zip(NAMES,kp,cf)}})
        r.save(filename=f"viz_{ex}_{i}.jpg")
json.dump(out,open("kp_test.json","w"),indent=1)
for ex,v in out.items(): print(ex,[None if x is None else sum(1 for k in x["kp"].values() if k[2]>0.5) for x in v])
