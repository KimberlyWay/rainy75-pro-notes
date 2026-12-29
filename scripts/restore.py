# Over the cable: puts keys and lighting back as they are in the copy. Writes only what differs, then compares everything.
import sys,json,time; sys.path.insert(0,sys.argv[1]); from cable import *
o=json.load(open(sys.argv[2])); v=Via(); m=v.buf(0x12,0x400); l=v.light(); mac=v.buf(0x0E,512)
json.dump(dict(keymap=m,light=l,macro=mac),open(sys.argv[3],'w'))
w=lambda b,i:f'{b[i]<<8|b[i+1]:04X}'
d=[i for i in range(0,0x400,2) if m[i:i+2]!=o['keymap'][i:i+2]]
print('keys that differ:',[(f'layer {i//256} place {i%256//2}',w(m,i),'->',w(o['keymap'],i)) for i in d]); print('light now',l,'copy',o['light']); print('macros same:',mac==o['macro'])
for i in d:
    p=i%256//2; v.ask([5,i//256,p//16,p%16,*o['keymap'][i:i+2]],write=True,echo=6)
for n in (4,1,3,2):
    if l[n-1]!=o['light'][n-1]: v.ask([7,3,n,*o['light'][n-1]],write=True,echo=3)
time.sleep(.5); print('AFTER: keys same:',v.buf(0x12,0x400)==o['keymap'],'| light same:',v.light()==o['light'],v.light(),'| macros same:',v.buf(0x0E,512)==o['macro'])
