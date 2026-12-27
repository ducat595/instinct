#!/usr/bin/env python3
"""Real upstream Rust/C workspace integration on the host; no Garmin calls."""
import ctypes as c, pathlib, subprocess, sys, datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from fetch_upstream import main as fetch, FILES
def main():
    fetch()
    sys.path.insert(0,str(ROOT/'upstream'))
    import facekit as fk
    out=ROOT/'out';out.mkdir(exist_ok=True)
    subprocess.run(['rustc','--edition','2021','--crate-type','cdylib','-C','overflow-checks=on','-O','arm/renderer.rs','-o',str(out/'libarm_workspace.so')],cwd=ROOT,check=True)
    subprocess.run(['cc','-shared','-fPIC','-O2','-Wall','-Wextra','-Werror','-DIFC1_NO_STACK_WRAPPERS','face.c','ifc1_bridge.c','arm/prepare.c','-o',str(out/'libarm_prepare.so')],cwd=ROOT,check=True)
    rust=c.CDLL(str(out/'libarm_workspace.so'),mode=c.RTLD_GLOBAL)
    bridge=c.CDLL(str(out/'libarm_prepare.so'))
    class Data(c.Structure):
        _fields_=[(n,c.c_uint32) for n in ('hour','minute','year','month','day','battery')]
    P=c.POINTER(c.c_uint8)
    for f in (rust.ifc1_arm_workspace_size,rust.ifc1_arm_workspace_align):
        f.argtypes=[];f.restype=c.c_size_t
    size=rust.ifc1_arm_workspace_size();alignment=rust.ifc1_arm_workspace_align()
    assert 0<size<8192 and alignment>0
    raw=(c.c_uint8*(size+alignment+2))()
    c.memset(raw,0xa5,len(raw))
    address=(c.addressof(raw)+alignment)&~(alignment-1)
    delta=address-c.addressof(raw)
    assert delta>=1 and delta+size<len(raw)
    work=c.cast(address,P)
    gate=(c.c_uint8*2049)();pixels=(c.c_uint8*2048)()
    prepare=bridge.arm_research_prepare
    prepare.argtypes=[P,c.c_size_t,c.POINTER(Data),P,c.c_size_t,P,c.c_size_t,P,c.c_size_t]
    prepare.restype=c.c_int
    count=0
    for name in FILES:
        if not name.endswith('.FACE'):continue
        path=ROOT/'upstream'/pathlib.Path(name).name
        b=path.read_bytes();buf=(c.c_uint8*len(b)).from_buffer_copy(b)
        for h,m,bat in ((0,0,0),(12,34,50),(23,59,100)):
            d=Data(h,m,2026,12,27,bat)
            c.memset(work,0xa5,size)
            assert prepare(buf,len(b),c.byref(d),pixels,len(pixels),gate,len(gate),work,size)==1,path.name
            vals={fk.HOUR24:h,fk.MINUTE:m,fk.YEAR:2026,fk.MONTH:12,fk.DAY:27,fk.BATTERY:bat,fk.IS24H:1,fk.WEEKDAY:(datetime.date(2026,12,27).weekday()+1)%7}
            cv,_=fk.render(b,vals)
            expected=bytes(sum(int(bool(cv.px[y][x+i]))<<(7-i) for i in range(8)) for y in range(128) for x in range(0,128,8))
            assert bytes(pixels)==expected,path.name
            assert bytes(raw[:delta])==b'\xa5'*delta
            assert bytes(raw[delta+size:])==b'\xa5'*(len(raw)-delta-size)
            count+=1
        print('PASS caller-owned Rust workspace',path.name)
    assert count==21
    c.memset(pixels,0x5a,len(pixels))
    d=Data(12,34,2026,12,27,50)
    assert not prepare(buf,len(b),c.byref(d),pixels,len(pixels),gate,len(gate),work,size-1)
    assert not prepare(buf,len(b),c.byref(d),pixels,len(pixels),gate,len(gate),c.cast(address+1,P),size)
    assert not prepare(buf,len(b),c.byref(d),pixels,len(pixels),gate,len(gate)-1,work,size)
    assert not prepare(buf,len(b),c.byref(d),pixels,len(pixels)-1,gate,len(gate),work,size)
    assert not prepare(buf,len(b),c.byref(d),pixels,len(pixels),gate,len(gate),gate,size)
    assert not prepare(buf,len(b),c.byref(d),pixels,len(pixels),gate,len(gate),None,size)
    d.minute=60
    assert not prepare(buf,len(b),c.byref(d),pixels,len(pixels),gate,len(gate),work,size)
    assert bytes(pixels)==b'\x5a'*len(pixels)
    print('PASS 21 comparisons; workspace reuse, canaries and 7 negative boundary cases')
    print(f'Host workspace {size} bytes, alignment {alignment}; ARM size measured separately')
if __name__=='__main__':main()
