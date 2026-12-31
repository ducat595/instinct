#!/usr/bin/env python3
"""Read-only static inventory of BLE service calls in Sensor Hub 1.60.
No firmware output, no calls to a radio or vehicle. Not a runtime API test.
"""
import hashlib
import struct
import sys
from pathlib import Path

SHA = '49014d096bf31952c4898e2df5f6a93be87547e57957ee528c0a1fa383bcfba1'
# Candidate API names: S132 v5.0.0 headers (S332 metadata indicates 5.0.1).
# The S332 ABI must still be independently verified.
OPS = {0x8a:'scan_start', 0x8b:'scan_stop', 0x8c:'connect',
       0x94:'primary_service_discover', 0x96:'characteristic_discover',
       0x97:'descriptor_discover', 0x9a:'read', 0x9c:'write', 0x9d:'hv_confirm'}

def check(ok, msg):
    if not ok: raise ValueError(msg)

def extract(raw):
    check(len(raw)==453544 and hashlib.sha256(raw).hexdigest()==SHA,'unexpected firmware')
    check(raw[:8]==b'GARMINd\0','bad magic')
    p=8; chunks=[]; rect=0; end=False
    while p+4<=len(raw):
        k,n=struct.unpack_from('<HH',raw,p);q=p+4+n
        check(q<=len(raw),'truncated record')
        if k==0x401: chunks.append(raw[p+4:q])
        if k==1:
            check(n==1 and sum(raw[:q])%256==0,'bad rectifier');rect+=1
        p=q
        if k==0xffff:
            check(n==0 and p==len(raw),'bad terminator');end=True;break
    im=b''.join(chunks)
    check(end and rect==4 and len(chunks)==7 and len(im)==449380,'bad layout')
    return im[64:]

def bl_target(a,lo,hi):
    if lo&0xf800!=0xf000 or hi&0xd000!=0xd000: return None
    s=(lo>>10)&1;j1=(hi>>13)&1;j2=(hi>>11)&1
    off=(s<<24)|((1^s^j1)<<23)|((1^s^j2)<<22)|((lo&0x3ff)<<12)|((hi&0x7ff)<<1)
    if s: off-=1<<25
    return a+4+off

def main(path):
    raw=path.read_bytes();b=extract(raw)
    # 0x2d000 is candidate application vector table after the SoftDevice.
    # The scan uses halfword alignment and may include data or second halfwords.
    start=0x2d000
    check(struct.unpack_from('<II',b,start)==(0x20006470,0x2e729),'unexpected app vector')
    print('PASS exact Sensor Hub input, container integrity and candidate application vector')
    stubs={}
    for op,name in OPS.items():
        sig=bytes([op,0xdf,0x70,0x47])
        matches=[i for i in range(start,len(b)-3,2) if b[i:i+4]==sig]
        check(len(matches)==1,'missing or ambiguous veneer: '+name)
        stubs[matches[0]]=op
    counts={op:0 for op in OPS}
    for i in range(start,len(b)-3,2):
        a,z=struct.unpack_from('<HH',b,i)
        target=bl_target(i,a,z)
        if target in stubs: counts[stubs[target]]+=1
    for op,name in OPS.items():
        print(f'{name}: veneer 1, BL-like references {counts[op]}')
    check(all(counts.values()),'missing reference candidate')
    check(path.read_bytes()==raw,'source modified')
    print('PASS source unchanged; no output firmware')
    print('Candidate names and counts are static evidence only; not a proven host API or runtime path.')

if __name__=='__main__':main(Path(sys.argv[1]))
