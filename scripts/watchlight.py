# Over the cable, reads only: prints the lighting values whenever they change. Ends 40 s after the last change or after 10 min.
import sys,time; sys.path.insert(0,sys.argv[1]); from cable import *
v=Via(); last=None; t0=time.time(); at=None; n=0
while time.time()-t0<600:
    try: l=v.light()
    except Exception as e: print(time.strftime('%H:%M:%S'),'no answer',type(e).__name__,flush=True); time.sleep(2); continue
    if l!=last:
        print(time.strftime('%H:%M:%S'),'brightness',l[0],'effect',l[1],'speed',l[2],'colour',l[3],flush=True)
        if last is not None: at=time.time(); n+=1
        last=l
    if at and time.time()-at>40: break
    time.sleep(.25)
print('end, changes:',n)
