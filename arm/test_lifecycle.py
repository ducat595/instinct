#!/usr/bin/env python3
"""Execute lifecycle against the real Rust renderer and fault-injected host I/O."""
import ctypes as c, pathlib, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from fetch_upstream import main as fetch
def main():
 fetch()
 out=ROOT/'out';out.mkdir(exist_ok=True)
 # test_workspace.py runs first, producing this exact Rust library.
 rust=c.CDLL(str(out/'libarm_workspace.so'),mode=c.RTLD_GLOBAL)
 subprocess.run(['cc','-shared','-fPIC','-O2','-Wall','-Wextra','-Werror','-DIFC1_NO_STACK_WRAPPERS',
 'face.c','ifc1_bridge.c','arm/prepare.c','arm/lifecycle.c','-o',str(out/'libcycle.so')],cwd=ROOT,check=True)
 lib=c.CDLL(str(out/'libcycle.so')); P=c.POINTER(c.c_uint8); S=c.c_size_t; V=c.c_void_p
 class Data(c.Structure): _fields_=[(n,c.c_uint32) for n in ('hour','minute','year','month','day','battery')]
 CB0=c.CFUNCTYPE(c.c_int,V); LOAD=c.CFUNCTYPE(c.c_int,V,P,S,c.POINTER(S))
 STATE=c.CFUNCTYPE(c.c_int,V,P); PRESENT=STATE
 RECT=c.CFUNCTYPE(None,V,c.c_int,c.c_int,c.c_int,c.c_int,c.c_int)
 class Ops(c.Structure): _fields_=[('ctx',V),('disabled',CB0),('load',LOAD),('state_read',STATE),('state_commit',STATE),('present',PRESENT)]
 for f in (rust.ifc1_arm_workspace_size,rust.ifc1_arm_workspace_align):
  f.argtypes=[];f.restype=S
 size=rust.ifc1_arm_workspace_size();align=rust.ifc1_arm_workspace_align()
 raw=(c.c_uint8*(size+align))();work=c.cast((c.addressof(raw)+align-1)&~(align-1),P)
 buf=(c.c_uint8*32768)();px=(c.c_uint8*2048)();gate=(c.c_uint8*2049)()
 data=Data(12,34,2026,12,28,50)
 file=(ROOT/'upstream/HELLO.FACE').read_bytes(); other=(ROOT/'upstream/HUD.FACE').read_bytes()
 state=None;flags={};events=[];screen=bytearray(16384);presented=[]
 @CB0
 def off(_):return flags.get('off',0)
 @LOAD
 def load(_,dst,cap,n):
  if flags.get('load_error'):return -1
  b=flags.get('file',file)
  if len(b)>cap:return -1
  c.memmove(dst,b,len(b));n[0]=len(b);return 1
 @STATE
 def read(_,dst):
  if flags.get('read_error'):return -1
  if state is None:return 0
  c.memmove(dst,state,10);return 1
 @STATE
 def commit(_,src):
  nonlocal state
  b=c.string_at(src,10);events.append(chr(b[0]))
  if flags.get('commit_fail')==chr(b[0]):return 0
  state=b
  if flags.get('bad_readback'):state=b'!'+b[1:]
  return 1
 @RECT
 def rect(_,x,y,w,h,ink):
  assert 0<=x<x+w<=128 and 0<=y<y+h<=128
  for yy in range(y,y+h):screen[yy*128+x:yy*128+x+w]=bytes([ink])*w
 lib.apac_blit_stock_inset.argtypes=[P,RECT,V];lib.apac_blit_stock_inset.restype=None
 @PRESENT
 def present(_,p):
  events.append('present');presented.append(c.string_at(p,2048))
  lib.apac_blit_stock_inset(p,rect,None)
  return 0 if flags.get('present_fail') else 1
 ops=Ops(None,off,load,read,commit,present)
 cycle=lib.apac_face_cycle
 cycle.argtypes=[c.POINTER(Ops),c.POINTER(Data),P,S,P,S,P,S,P,S];cycle.restype=c.c_int
 def run(**kw):
  return cycle(c.byref(ops),c.byref(data),buf,len(buf),px,len(px),gate,len(gate),work,kw.get('wn',size))
 def reset(**kw):
  nonlocal state
  state=None;flags.clear();flags.update(kw);events.clear();presented.clear();screen[:]=bytes([7])*16384
 reset();assert run()==1 and events==['R','present','G'];good=state
 assert state[0]==ord('G') and len(presented)==1
 for y in range(128):
  for x in range(128):
   protected=(2*x+1-210)**2+(2*y+1-44)**2<=54**2
   expected=7 if protected else (presented[0][y*16+x//8]>>(7-x%8))&1
   assert screen[y*128+x]==expected
 print('PASS real Rust render -> full screen except stock inset; R before draw, G after')
 events.clear();assert run()==1 and events==['present']
 print('PASS known good face: no repeated marker writes')
 reset();state=b'R'+good[1:];assert run()==0 and not events
 flags['file']=other;assert run()==1 and events==['R','present','G']
 print('PASS interrupted first draw quarantined; changed face retried')
 for cfg in ({'off':1},{'off':-1},{'load_error':True},{'file':b'bad'},{'read_error':True}):
  reset(**cfg);assert run()==0 and not events and not presented
 print('PASS five disabled, IO and malformed-file fallbacks')
 reset(commit_fail='R');assert run()==0 and events==['R']
 reset(bad_readback=True);assert run()==0 and events==['R']
 reset();assert run(wn=size-1)==0 and events==['R','X']
 reset(present_fail=True);assert run()==-1 and events==['R','present','X']
 reset(commit_fail='G');assert run()==-1 and events==['R','present','G'] and state[0]==ord('R')
 print('PASS marker failure/readback, insufficient workspace, present failure, final commit failure')
 print('PASS lifecycle fault injection; host only, no real storage durability or boot recovery claim')
if __name__=='__main__':main()
