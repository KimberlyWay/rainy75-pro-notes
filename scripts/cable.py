# Over the CABLE only (320F:5055, FF60). `backup FILE`: reads everything. Other commands: see below.
import sys,json; sys.path.insert(0,sys.argv[1]); from kb import *
READ=(0x01,0x04,0x08,0x0C,0x0D,0x0E,0x11,0x12)
WRITE=(0x05,0x07)          # one key, one lighting value; nothing else is ever sent
class Via:
    def __init__(s):
        l=[x for x in find() if x['pid']==0x5055 and x['page']==0xFF60 and x['usage']==0x61]
        assert len(l)==1,'no cable'; s.d=Dev(l[0]['path'])
    def ask(s,b,write=False,echo=None,ms=1000):
        assert b[0] in (WRITE if write else READ),b
        hid.HidD_FlushQueue(s.d.h); s.d.io(k.WriteFile,(c.c_ubyte*33)(0,*b),400,s.d.e2); end=time.time()+ms/1000; other=[]
        while time.time()<end:
            r=(c.c_ubyte*33)(); n=s.d.io(k.ReadFile,r,200,s.d.e)
            if n:
                r=list(r)[1:n]
                if r[:echo or 1]==list(b)[:echo or 1]: return r
                other.append(r[:8])
        return ('NO ECHO',other)
    def buf(s,cmd,size):
        out=[]
        while len(out)<size:
            o=len(out); n=min(28,size-o,256-o%256); r=s.ask([cmd,o>>8,o&255,n],echo=4); assert isinstance(r,list),r; out+=r[4:4+n]
        return out
    def light(s): return [s.ask([8,3,i],echo=3)[3:5 if i==4 else 4] for i in (1,2,3,4)]
    def key(s,l,p): return s.ask([4,l,p//16,p%16])
if __name__=='__main__':
    v=Via(); cmd=sys.argv[2]
    if cmd=='backup':
        a=dict(protocol=v.ask([1])[:4],layers=v.ask([0x11])[:3],macros=[v.ask([0x0C])[:3],v.ask([0x0D])[:4]],keymap=v.buf(0x12,0x400),macro=v.buf(0x0E,512),light=v.light())
        b=dict(a,keymap=v.buf(0x12,0x400),macro=v.buf(0x0E,512),light=v.light()); assert a==b,'two reads differ'
        json.dump(a,open(sys.argv[3],'x')); print('saved, read twice the same; light',a['light'],'macro bytes used',sum(x!=0 for x in a['macro']))
        print('single key reads:',[hx(v.key(l,p)[:8]) if isinstance(v.key(l,p),list) else v.key(l,p) for l,p in ((0,0),(0,17),(0,62),(1,32))])
