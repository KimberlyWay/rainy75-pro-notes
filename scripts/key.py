# Over the cable: one key on layer 3 (not in use) to another code and back; the whole map is compared with the copy.
import sys,json,time; sys.path.insert(0,sys.argv[1]); from cable import *
orig=json.load(open(sys.argv[2]))['keymap']; v=Via(); assert v.buf(0x12,0x400)==orig,'map differs from the copy'
L,P=3,62; o=(L*128+P)*2; was=orig[o:o+2]; print('layer 3, place 62 was',hx(was))
def put(code):
    r=v.ask([5,L,P//16,P%16,*code],write=True,echo=6); t=time.time(); now=v.buf(0x12,0x400); d=[(i,orig[i],now[i]) for i in range(0x400) if now[i]!=orig[i]]
    print(time.strftime('%H:%M:%S'),'write',hx(code),'answer',hx(r[:8]) if isinstance(r,list) else r,'differs from the copy at',d); return now
try:
    n=put([0,0x47] if was!=[0,0x47] else [0,0x48]); print('taken:',n[o:o+2]!=was)
    time.sleep(.5); print('still there after 0.5 s:',v.buf(0x12,0x400)[o:o+2])
finally:
    print('back as before:',put(was)==orig)
