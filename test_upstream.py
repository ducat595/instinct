#!/usr/bin/env python3
"""Optional actual upstream Rust/Python integration test. Not a firmware builder."""
import ctypes as c, datetime, pathlib, subprocess, sys
from fetch_upstream import main as fetch, FILES
ROOT=pathlib.Path(__file__).resolve().parent

def main():
 fetch()
 sys.path.insert(0,str(ROOT/'upstream'))
 import facekit as fk
 out=ROOT/'out';out.mkdir(exist_ok=True)
 subprocess.run(['rustc','--edition','2021','--crate-type','cdylib','-C','overflow-checks=on','-O',str(ROOT/'ifc1_rust_bridge.rs'),'-o',str(out/'libifc1_rust.so')],check=True)
 subprocess.run(['cc','-shared','-fPIC','-O2',str(ROOT/'face.c'),str(ROOT/'ifc1_bridge.c'),'-o',str(out/'libifc1_c.so')],check=True)
 class Data(c.Structure): _fields_=[(n,c.c_uint32) for n in ('hour','minute','year','month','day','battery')]
 P=c.POINTER(c.c_uint8)
 rust=c.CDLL(str(out/'libifc1_rust.so')); gate=c.CDLL(str(out/'libifc1_c.so'))
 rust.ifc1_rust_render.argtypes=[P,c.c_size_t,c.POINTER(Data),P];rust.ifc1_rust_render.restype=c.c_int
 gate.ifc1_preflight_ws.argtypes=[P,c.c_size_t,P,c.c_size_t];gate.ifc1_preflight_ws.restype=c.c_int
 engine_t=c.CFUNCTYPE(c.c_int,P,c.c_size_t,c.POINTER(Data),P)
 rect_t=c.CFUNCTYPE(None,c.c_void_p,c.c_int,c.c_int,c.c_int,c.c_int,c.c_int)
 engine=engine_t(('ifc1_rust_render',rust))
 gate.ifc1_preview_ws.argtypes=[P,c.c_size_t,c.POINTER(Data),P,engine_t,rect_t,c.c_void_p,P,c.c_size_t];gate.ifc1_preview_ws.restype=c.c_int
 work=(c.c_uint8*2049)()
 samples=sorted(ROOT/'upstream'/pathlib.Path(name).name for name in FILES if name.endswith('.FACE'))
 assert len(samples)==7 and all(p.is_file() for p in samples), 'missing pinned examples'
 for p in samples:
  file=p.read_bytes();buf=(c.c_uint8*len(file)).from_buffer_copy(file)
  assert gate.ifc1_preflight_ws(buf,len(file),work,len(work))==1,p.name+' preflight'
  for h,m,b in [(0,0,0),(12,34,50),(23,59,100)]:
   d=Data(h,m,2026,12,27,b);px=(c.c_uint8*2048)();screen=bytearray([7])*16384
   @rect_t
   def rect(ctx,x,y,w,h,ink):
    for yy in range(y,y+h): screen[yy*128+x:yy*128+x+w]=bytes([ink])*w
   assert gate.ifc1_preview_ws(buf,len(file),c.byref(d),px,engine,rect,None,work,len(work))==1,p.name+' engine'
   vals={fk.HOUR24:h,fk.MINUTE:m,fk.YEAR:2026,fk.MONTH:12,fk.DAY:27,fk.BATTERY:b,fk.IS24H:1,fk.WEEKDAY:(datetime.date(2026,12,27).weekday()+1)%7}
   cv,_=fk.render(file,vals)
   expected=bytes(sum((1 if cv.px[y][x+i] else 0)<<(7-i) for i in range(8)) for y in range(128) for x in range(0,128,8))
   assert bytes(px)==expected,p.name+' Rust/Python full-canvas mismatch'
   assert screen[:49*128]==bytes([7])*(49*128),p.name+' upper area changed'
   assert screen[49*128:]==bytes(int(bool(v)) for row in cv.px[49:] for v in row),p.name+' lower output mismatch'
  print('PASS actual upstream sample:',p.name,'(3 sets of values)')
 print('PASS 7 pinned samples, 21 pixel comparisons')
if __name__=='__main__':main()
