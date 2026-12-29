import ctypes as c, time, threading, json, sys, os
from ctypes import wintypes as w
k=c.WinDLL('kernel32',use_last_error=True); hid=c.WinDLL('hid'); sa=c.WinDLL('setupapi',use_last_error=True)
class GUID(c.Structure): _fields_=[('a',c.c_uint32),('b',c.c_uint16),('c',c.c_uint16),('d',c.c_ubyte*8)]
class IFD(c.Structure): _fields_=[('cb',w.DWORD),('g',GUID),('f',w.DWORD),('r',c.c_void_p)]
class ATTR(c.Structure): _fields_=[('s',w.ULONG),('v',w.USHORT),('p',w.USHORT),('n',w.USHORT)]
class CAPS(c.Structure): _fields_=[('usage',w.USHORT),('page',w.USHORT),('inl',w.USHORT),('outl',w.USHORT),('featl',w.USHORT),('rest',w.USHORT*27)]
class OV(c.Structure): _fields_=[('i',c.c_void_p),('ih',c.c_void_p),('o',w.DWORD),('oh',w.DWORD),('e',w.HANDLE)]
sa.SetupDiGetClassDevsW.restype=c.c_void_p; k.CreateFileW.restype=c.c_void_p; k.CreateEventW.restype=c.c_void_p
for f in (sa.SetupDiEnumDeviceInterfaces,): f.argtypes=[c.c_void_p,c.c_void_p,c.c_void_p,w.DWORD,c.c_void_p]
sa.SetupDiGetDeviceInterfaceDetailW.argtypes=[c.c_void_p,c.c_void_p,c.c_void_p,w.DWORD,c.c_void_p,c.c_void_p]
for f in (k.ReadFile,k.WriteFile): f.argtypes=[c.c_void_p,c.c_void_p,w.DWORD,c.c_void_p,c.c_void_p]
k.CloseHandle.argtypes=[c.c_void_p]; k.CancelIoEx.argtypes=[c.c_void_p,c.c_void_p]; k.WaitForSingleObject.argtypes=[c.c_void_p,w.DWORD]
k.GetOverlappedResult.argtypes=[c.c_void_p,c.c_void_p,c.c_void_p,w.BOOL]; k.ResetEvent.argtypes=[c.c_void_p]
hid.HidD_GetAttributes.argtypes=[c.c_void_p,c.c_void_p]; hid.HidD_GetPreparsedData.argtypes=[c.c_void_p,c.c_void_p]; hid.HidP_GetCaps.argtypes=[c.c_void_p,c.c_void_p]; hid.HidD_FreePreparsedData.argtypes=[c.c_void_p]; hid.HidD_FlushQueue.argtypes=[c.c_void_p]
BAD=c.c_void_p(-1).value
def paths():
    g=GUID(); hid.HidD_GetHidGuid(c.byref(g)); h=sa.SetupDiGetClassDevsW(c.byref(g),None,None,0x12); i=0
    while True:
        d=IFD(); d.cb=c.sizeof(d)
        if not sa.SetupDiEnumDeviceInterfaces(h,None,c.byref(g),i,c.byref(d)): break
        n=w.DWORD(); sa.SetupDiGetDeviceInterfaceDetailW(h,c.byref(d),None,0,c.byref(n),None)
        b=c.create_string_buffer(n.value); c.cast(b,c.POINTER(w.DWORD))[0]=8
        if sa.SetupDiGetDeviceInterfaceDetailW(h,c.byref(d),b,n,None,None): yield c.wstring_at(c.addressof(b)+4)
        i+=1
def find(pids=(0x0728,0x07A0)):
    out=[]
    for p in paths():
        if 'vid_320f' not in p.lower(): continue
        h=k.CreateFileW(p,0,3,None,3,0,None)
        if h==BAD: continue
        a=ATTR(); a.s=c.sizeof(a); hid.HidD_GetAttributes(h,c.byref(a)); pp=c.c_void_p(); cp=CAPS()
        if hid.HidD_GetPreparsedData(h,c.byref(pp)): hid.HidP_GetCaps(pp,c.byref(cp)); hid.HidD_FreePreparsedData(pp)
        k.CloseHandle(h)
        out.append(dict(path=p,pid=a.p,ver=a.n,page=cp.page,usage=cp.usage,inl=cp.inl,outl=cp.outl))
    return out
def ck(d):
    d=(list(d)+[0]*63)[:63]; return d+[(0xA1-sum(d))&255]
class Dev:
    def __init__(s,path):
        s.h=k.CreateFileW(path,0xC0000000,3,None,3,0x40000000,None)
        if s.h==BAD: raise OSError(c.get_last_error())
        s.e=k.CreateEventW(None,True,False,None); s.e2=k.CreateEventW(None,True,False,None)
    def io(s,f,buf,ms,e):
        o=OV(); o.e=e; k.ResetEvent(e); n=w.DWORD()
        if not f(s.h,buf,len(buf),None,c.byref(o)) and c.get_last_error()!=997: return None
        if k.WaitForSingleObject(e,ms)!=0: k.CancelIoEx(s.h,c.byref(o)); k.GetOverlappedResult(s.h,c.byref(o),c.byref(n),True); return None
        return n.value if k.GetOverlappedResult(s.h,c.byref(o),c.byref(n),False) else None
    def send(s,d,sum=True): b=(c.c_ubyte*65)(0,*(ck(d) if sum else (list(d)+[0]*64)[:64])); return s.io(k.WriteFile,b,400,s.e2)
    def recv(s,ms):
        b=(c.c_ubyte*65)(); n=s.io(k.ReadFile,b,ms,s.e); return list(b)[1:n] if n else None
    def ask(s,d,want,ms=500,tries=3,log=None):
        for _ in range(tries):
            hid.HidD_FlushQueue(s.h); s.send(d); end=time.time()+ms/1000
            while time.time()<end:
                r=s.recv(max(1,int((end-time.time())*1000)))
                if r and log is not None: log.append(r)
                if r and want(r): return r
        return None
    def close(s): k.CloseHandle(s.h)
hx=lambda r:' '.join(f'{x:02x}' for x in r) if r else None
