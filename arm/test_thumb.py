#!/usr/bin/env python3
"""Execute the linked Thumb code, not a host recompile. Synthetic RAM only."""
import datetime, pathlib, struct, sys
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_PROT_READ, UC_PROT_EXEC, UC_PROT_WRITE, UC_HOOK_MEM_WRITE
from unicorn.arm_const import (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,
    UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,
    UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_SP,UC_ARM_REG_LR,
    UC_ARM_REG_PC,UC_CPU_ARM_CORTEX_M4)
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'upstream'))
import facekit as fk

CODE=int(sys.argv[1],0) if len(sys.argv)>1 else 0x01000000
assert CODE in (0x01000000,0x000f2000)
WINDOW=0x4000; STOP=CODE+WINDOW
FILE=0x20000000; DATA=0x20010000; PIX=0x20012000
GATE=0x20014000; WORK=0x20016000; STACK=0x21000000; SP=STACK+0xff00
REGS=[UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11]
SAVED=[0x12345670+i for i in range(8)]

def parse_elf(path):
    b=path.read_bytes()
    assert b[:6]==b'\x7fELF\x01\x01' and struct.unpack_from('<H',b,18)[0]==40
    off=struct.unpack_from('<I',b,32)[0]
    entsize,count,shstr=struct.unpack_from('<HHH',b,46)
    assert entsize==40
    ss=[struct.unpack_from('<10I',b,off+i*entsize) for i in range(count)]
    def payload(s):return b[s[4]:s[4]+s[5]]
    names=payload(ss[shstr])
    def name(table,i):return table[i:].split(b'\0',1)[0].decode()
    sym={}; mapped=[];layout=None
    for s in ss:
        sn=name(names,s[0])
        if s[2]&2 and s[5]:
            assert CODE<=s[3]<s[3]+s[5]<=STOP,'unexpected synthetic section'
            assert not s[2]&1,'unexpected writable static data'
            mapped.append((s[3],payload(s) if s[1]!=8 else bytes(s[5])))
        if sn=='.apac_layout':layout=struct.unpack('<6I',payload(s))
        if s[1]==2:
            st=payload(ss[s[6]])
            assert s[9]==16
            for i in range(0,s[5],16):
                no,val,sz,info,other,ndx=struct.unpack_from('<IIIBBH',b,s[4]+i)
                if no and ndx:sym[name(st,no)]=val
    assert layout and layout[4:]==(2048,2049)
    assert 'arm_research_prepare' in sym
    return mapped,sym,layout

def expected(file,h,m,bat):
    values={fk.HOUR24:h,fk.MINUTE:m,fk.YEAR:2026,fk.MONTH:12,fk.DAY:27,
        fk.BATTERY:bat,fk.IS24H:1,fk.WEEKDAY:(datetime.date(2026,12,27).weekday()+1)%7}
    cv,_=fk.render(file,values)
    return bytes(sum(int(bool(cv.px[y][x+i]))<<(7-i) for i in range(8)) for y in range(128) for x in range(0,128,8))

def run(mapped,syms,layout,file,h,m,bat,case='normal'):
    work,alignment,*_=layout
    assert work<4096 and WORK%alignment==0
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
    u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M4)
    u.mem_map(CODE,WINDOW)
    u.mem_map(STOP,0x1000,UC_PROT_READ|UC_PROT_EXEC)
    for a,d in mapped:u.mem_write(a,d)
    u.mem_protect(CODE,WINDOW,UC_PROT_READ|UC_PROT_EXEC)
    u.mem_map(FILE,0x8000)
    u.mem_write(FILE,file)
    u.mem_protect(FILE,0x8000,UC_PROT_READ)
    u.mem_map(DATA,0x1000)
    u.mem_write(DATA,struct.pack('<6I',h,m,2026,12,27,bat))
    u.mem_protect(DATA,0x1000,UC_PROT_READ)
    for a in (PIX,GATE,WORK):
        u.mem_map(a,0x1000)
        u.mem_write(a,b'\xa5'*0x1000)
    u.mem_map(STACK,0x10000)
    u.mem_write(STACK,b'\x7b'*0x10000)
    args=[2048,GATE,2049,WORK,work]
    if case=='short_work':args[-1]-=1
    if case=='overlap':args[3]=GATE
    if case=='short_gate':args[2]-=1
    if case=='short_bitmap':args[0]-=1
    u.mem_write(SP,struct.pack('<5I',*args))
    for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),(FILE,len(file),DATA,PIX)):u.reg_write(r,v)
    for r,v in zip(REGS,SAVED):u.reg_write(r,v)
    u.reg_write(UC_ARM_REG_SP,SP);u.reg_write(UC_ARM_REG_LR,STOP|1)
    writes=[SP]
    def stack_write(uc,access,address,size,value,user):
        writes[0]=min(writes[0],address)
    u.hook_add(UC_HOOK_MEM_WRITE,stack_write,begin=STACK,end=SP-1)
    u.emu_start(syms['arm_research_prepare']|1,STOP,count=20_000_000)
    assert u.reg_read(UC_ARM_REG_PC)==STOP,('did not return',case,hex(u.reg_read(UC_ARM_REG_PC)))
    assert u.reg_read(UC_ARM_REG_SP)==SP,'stack not restored'
    assert [u.reg_read(r) for r in REGS]==SAVED,'AAPCS callee-saved register corruption'
    assert bytes(u.mem_read(SP,20))==struct.pack('<5I',*args),'arguments clobbered'
    result=u.reg_read(UC_ARM_REG_R0)
    if case=='normal':
        assert result==1,('render failed',h,m,bat)
        assert bytes(u.mem_read(PIX,2048))==expected(file,h,m,bat),'ARM/Python bitmap mismatch'
    else:
        assert result==0,('bad input accepted',case)
        assert bytes(u.mem_read(PIX,2048))==b'\xa5'*2048,'invalid input changed bitmap'
    for a,n in ((PIX,2048),(GATE,2049),(WORK,work)):
        assert bytes(u.mem_read(a+n,0x1000-n))==b'\xa5'*(0x1000-n),'buffer overrun'
    return SP-writes[0]

def main():
    mapped,syms,layout=parse_elf(ROOT/'out/arm/probe.elf')
    print(f'Research-only code window {CODE:#010x}..{STOP:#010x}; allocated span {max(a+len(d) for a,d in mapped)-CODE} bytes')
    cases=0;high=0
    for p in sorted((ROOT/'upstream').glob('*.FACE')):
        b=p.read_bytes()
        for h,m,bat in ((0,0,0),(12,34,50),(23,59,100)):
            high=max(high,run(mapped,syms,layout,b,h,m,bat));cases+=1
        print('PASS actual Cortex-M4 Thumb execution',p.name,flush=True)
    assert cases==21
    b=(ROOT/'upstream/HELLO.FACE').read_bytes()
    for case in ('short_work','overlap','short_gate','short_bitmap'):
        high=max(high,run(mapped,syms,layout,b,12,34,50,case))
    high=max(high,run(mapped,syms,layout,b,12,60,50,'invalid_minute'))
    damaged=b'BAD!'+b[4:]
    high=max(high,run(mapped,syms,layout,damaged,12,34,50,'invalid_file'))
    print('PASS 21 ARM/Python comparisons; 6 bad-input cases; AAPCS registers, SP, buffer guards')
    print(f'Deepest observed stack write below entry SP: {high} bytes (not worst-case stack bound)')
    print('Synthetic CPU/RAM only. No Garmin ABI, flash, peripherals, scheduler, or recovery simulation.')
if __name__=='__main__':main()
