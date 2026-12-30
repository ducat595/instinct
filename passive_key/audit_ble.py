#!/usr/bin/env python3
"""Read-only APAC Bluetooth evidence audit. No key, device I/O, or patched firmware."""
import hashlib, struct, sys
from pathlib import Path
SHA='68d1dd338f7f1c07f993d56d0a9381382f055a0c532b3e5ee8df7776782e7def'
def main(path):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SHA: raise ValueError('Exact APAC 19.01 required')
    assert raw[:8]==b'GARMINd\0'
    p=8; records=[]; checks=0
    while p<len(raw):
        t,n=struct.unpack_from('<HH',raw,p); end=p+4+n
        assert end<=len(raw)
        records.append((t,raw[p+4:end]))
        if t==1:
            assert n==1 and sum(raw[:end])%256==0; checks+=1
        p=end
        if t==0xffff:
            assert n==0 and p==len(raw); break
    assert records[-1]==(0xffff,b'') and checks==4
    headers=[d for t,d in records if t==7]; assert len(headers)==1
    h=headers[0]; assert struct.unpack_from('<H',h,2)[0]==0x2bd
    im=b''.join(d for t,d in records if t==0x2bd)
    assert len(im)==3121664 and sum(im)%256==0
    assert struct.unpack_from('<H',im,0x68)[0]==3273 and struct.unpack_from('<H',im,0x6c)[0]==1901
    assert hashlib.sha1(im[:0x2fa160]).digest()==im[0x2fa160:0x2fa174]
    print('PASS exact APAC 3273/19.01, integrity, 4 container rectifiers')
    print('Declared component types:',','.join(hex(struct.unpack_from('<H',d,2)[0]) for d in headers))
    start=im.index(b'Init GAP Status')-7
    wanted=[-1,0,1,2,3,4,21,22,23,24,25,26]
    for k in wanted:
        i=start+103*k; rec=im[i:i+103]
        assert len(rec)==103 and rec[3:7]==b'%o\x04 '
        msg=rec[7:].split(b'\0')[0]
        msg=''.join(chr(c) for c in msg if 32<=c<127)
        print(f'{i+0x2000:#010x} log tag {rec[:3].hex()} {msg}')
    for needle in (b'BLE Radio Power',b'BLE Radio NRF Error',b'BLE Radio Line'):
        i=im.index(needle)
        print(f'{i+0x2000:#010x} string {needle.decode()}')
    assert path.read_bytes()==raw
    print('PASS source unchanged; no device I/O')
    print('Evidence only: log records are not callable BLE APIs or proof of generic GATT access.')
if __name__=='__main__':main(Path(sys.argv[1]))
