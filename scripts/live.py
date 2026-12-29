# Over the cable: one lighting value at a time, read back, then all put back. Needs the full copy first.
import sys,json,time; sys.path.insert(0,sys.argv[1]); from cable import *
orig=json.load(open(sys.argv[2]))['light']; v=Via(); start=v.light(); print('now',start,'copy',orig); assert start==orig,'lighting differs from the copy'
def put(i,val):
    r=v.ask([7,3,i,*val],write=True,echo=3); t=time.time(); got=None
    while time.time()-t<.6:
        got=v.light()[i-1]
        if got==list(val): break
        time.sleep(.05)
    print(time.strftime('%H:%M:%S'),'value',i,'->',val,'answer',r[:6] if isinstance(r,list) else r,'read back',got,'OK' if got==list(val) else 'NOT TAKEN'); return got==list(val)
try:
    put(2,[6]); time.sleep(2)             # still light
    put(4,[148,255]); time.sleep(3)       # blue
    put(4,[85,255]); time.sleep(3)        # green
    put(1,[2]); time.sleep(3)             # dim
finally:
    for i in (4,1,3,2): put(i,orig[i-1])
    print('back as before:',v.light()==orig)
