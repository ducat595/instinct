#!/usr/bin/env python3
"""Read-only audit of APAC 3273/19.01. Prints evidence; never emits a GCD.
A two-branch no-op routing experiment is performed only on an in-memory copy.
No device access, version change, checksum repair, or updater invocation.
"""
import argparse, hashlib, struct
from pathlib import Path
SHA='68d1dd338f7f1c07f993d56d0a9381382f055a0c532b3e5ee8df7776782e7def'
BASE=0x2000
SPLIT=0xfe000
PAINT=0x58496
TICK=0x57e5e
RENDER=0x67a04
TAIL=0xf1828
END=0x100000

def require(ok,msg):
    if not ok: raise ValueError(msg)

def sha(b): return hashlib.sha256(b).hexdigest()
def u16(b,o=0): return struct.unpack_from('<H',b,o)[0]
def u32(b,o=0): return struct.unpack_from('<I',b,o)[0]
def stock(raw):
    require(sha(raw)==SHA,'exact stock SHA-256 required')
    require(raw[:8]==b'GARMINd\0','bad magic')
    pos=8; chunks=[]; header=[]; count=0; end=False; original=[]
    while pos+4<=len(raw):
        t,n=struct.unpack_from('<HH',raw,pos); stop=pos+4+n
        require(stop<=len(raw),'truncated TLV')
        d=raw[pos+4:stop];original.append(struct.pack('<HH',t,n)+d)
        if t==1:
            require(n==1 and sum(raw[:stop])%256==0,'bad rectifier');count+=1
        if t==7:header.append(d)
        if t==0x2bd:chunks.append(d)
        require(t!=0x505,'unexpected loader region')
        pos=stop
        if t==0xffff:
            require(n==0 and pos==len(raw),'bad terminator');end=True;break
    require(end and count==4 and len(header)==1 and len(chunks)==48,'unexpected record layout')
    require(raw[:8]+b''.join(original)==raw,'stock roundtrip mismatch')
    h=header[0];im=b''.join(chunks)
    require(len(h)==16 and h[0]==0 and u16(h,2)==0x2bd and u32(h,4)==len(im),'unexpected header')
    require((u16(h,8),u16(h,14),u16(im,0x68),u16(im,0x6c))==(3273,1901,3273,1901),'wrong model/version')
    require(len(im)==3121664 and sum(im)%256==0,'bad main image')
    require(hashlib.sha1(im[:0x2fa160]).digest()==im[0x2fa160:0x2fa174],'bad embedded SHA1')
    return im

def encode(at,dest,link):
    delta=dest-at-4
    require(not (at&1 or dest&1) and -(1<<24)<=delta<(1<<24),'branch range/alignment')
    imm=delta&0x1ffffff;s=(imm>>24)&1;i1=(imm>>23)&1;i2=(imm>>22)&1
    j1=1^i1^s;j2=1^i2^s
    hi=0xf000|(s<<10)|((imm>>12)&0x3ff)
    lo=(0xd000 if link else 0x9000)|(j1<<13)|(j2<<11)|((imm>>1)&0x7ff)
    return struct.pack('<HH',hi,lo)

def decode(at,b):
    a,z=struct.unpack('<HH',b)
    if a&0xf800!=0xf000 or z&0xd000 not in (0x9000,0xd000):return None
    s=(a>>10)&1;j1=(z>>13)&1;j2=(z>>11)&1
    imm=(s<<24)|((1^j1^s)<<23)|((1^j2^s)<<22)|((a&0x3ff)<<12)|((z&0x7ff)<<1)
    if s:imm-=1<<25
    return at+4+imm, bool(z&0x4000)

def get(im,a,n):
    require(BASE<=a<=END-n,'internal address outside image')
    return im[a-BASE:a-BASE+n]

def guard(im):
    require(get(im,PAINT,4)==bytes.fromhex('0ff0b5fa'),'paint old bytes changed')
    require(get(im,TICK,4)==bytes.fromhex('0ff0d1fd'),'tick old bytes changed')
    require(get(im,RENDER,12)==bytes.fromhex('2de9f04f2ded028bb3b00546'),'renderer entry changed')
    require(get(im,TAIL,END-TAIL)==b'\xff'*(END-TAIL),'tail not all FF')
    require(decode(PAINT,get(im,PAINT,4))==(RENDER,True),'wrong paint target')
    require(decode(TICK,get(im,TICK,4))==(RENDER,True),'wrong tick target')

def plan(im):
    guard(im)
    # Replace just the paint caller in RAM; tail branch preserves original LR.
    changes=[(PAINT,get(im,PAINT,4),encode(PAINT,TAIL,True)),(TAIL,b'\xff'*4,encode(TAIL,RENDER,False))]
    copy=bytearray(im);allowed=set()
    for a,old,new in changes:
        p=a-BASE;require(copy[p:p+len(old)]==old,'old bytes mismatch')
        require(not allowed.intersection(range(p,p+len(new))),'overlap')
        allowed.update(range(p,p+len(new)));copy[p:p+len(new)]=new
    changed={i for i,(a,b) in enumerate(zip(im,copy)) if a!=b}
    require(changed<=allowed and len(changed)>0,'unexpected byte changes')
    require(decode(PAINT,get(copy,PAINT,4))==(TAIL,True),'bad redirect')
    require(decode(TAIL,get(copy,TAIL,4))==(RENDER,False),'bad tail return')
    require(get(copy,TICK,4)==get(im,TICK,4) and get(copy,RENDER,12)==get(im,RENDER,12),'stock code changed')
    require(copy[SPLIT:]==im[SPLIT:],'external region changed')
    require(copy[:0x70]==im[:0x70],'startup/identity changed')
    for a,old,new in reversed(changes):copy[a-BASE:a-BASE+len(new)]=old
    require(copy==im,'reverse failed')
    return changes,len(changed)

def refs(im):
    # Approximate halfword scan, not a disassembly; data may look like branches.
    # Counts literal pointers to first 4 candidate bytes, not computed pointers.
    branches=[];literals=[]
    for base,region in ((BASE,im[:SPLIT]),(0x10060000,im[SPLIT:])):
        for i in range(0,len(region)-3,2):
            v=decode(base+i,region[i:i+4])
            if v and TAIL<=v[0]<TAIL+4:branches.append((base+i,v[0]))
        for i in range(0,len(region)-3,4):
            if TAIL<=(u32(region,i)&~1)<TAIL+4:literals.append(base+i)
    return branches,literals

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('stock',type=Path);a=p.parse_args()
    raw=a.stock.read_bytes();im=stock(raw)
    print('PASS exact APAC 3273/19.01 SHA-256, TLV roundtrip, 4 rectifiers, image checksum and embedded SHA1')
    changes,n=plan(im)
    for addr,old,new in changes:print(f'RAM-only test: {addr:#010x} {old.hex()} -> {new.hex()}')
    print(f'PASS {n} changed bytes in two 4-byte sites; external region, stock renderer, tick and startup/identity unchanged')
    print('PASS reverse changes: original main image byte-for-byte identical')
    for addr in (PAINT,TICK,RENDER,TAIL):
        bad=bytearray(im);bad[addr-BASE]^=1
        try:guard(bad)
        except ValueError:pass
        else:raise AssertionError('guard accepted corrupt old bytes')
    bad=bytearray(raw);bad[-1]^=1
    try:stock(bad)
    except ValueError:pass
    else:raise AssertionError('guard accepted altered stock')
    print('PASS 5 corruption guards')
    b,l=refs(im);print(f'Approximate refs to proposed 4-byte slot: direct branch-like patterns={len(b)}, aligned literal-like pointers={len(l)}')
    for x in b[:12]:print(' branch-like:',hex(x[0]),'->',hex(x[1]))
    for x in l[:12]:print(' literal-like:',hex(x))
    require(a.stock.read_bytes()==raw,'source changed during audit')
    print('PASS source file unchanged; NO modified GCD emitted')
    print('STOP: FF bytes do not prove executable space; computed references, boot integrity/acceptance, runtime and recovery unverified.')
if __name__=='__main__':main()
