"""F8 captures the screen and matches icons in templates/<item_id>.png. Screen pixels only."""
import glob,json,os,cv2,mss,numpy as np,keyboard
def scan():
    with mss.mss() as s: img=cv2.cvtColor(np.array(s.grab(s.monitors[1])),cv2.COLOR_BGRA2GRAY)
    hits=[]
    for f in glob.glob('templates/*.png'):
        t=cv2.imread(f,0); r=cv2.matchTemplate(img,t,cv2.TM_CCOEFF_NORMED); seen=[]
        for y,x in zip(*np.where(r>0.87)):
            if all(abs(x-a)+abs(y-b)>10 for a,b in seen):
                seen.append((x,y)); hits.append({"id":os.path.basename(f)[:-4],"x":int(x),"y":int(y),"score":float(r[y,x])})
    json.dump(sorted(hits,key=lambda h:(h["y"],h["x"])),open('scan.json','w'),indent=1); print(len(hits),"icons")
keyboard.add_hotkey('f8',scan); print("Hold Tab, press F8"); keyboard.wait('esc')
