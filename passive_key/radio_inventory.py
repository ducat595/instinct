#!/usr/bin/env python3
"""Read-only stock image comparison. No vehicle or watch access."""
import hashlib, re, struct, sys, zipfile
from pathlib import Path
EXPECTED={'APAC19.01':'68d1dd338f7f1c07f993d56d0a9381382f055a0c532b3e5ee8df7776782e7def','WW19.01':'fa017aa3da1bfcd615f4081e26b26595e9625026979559a5c9410f77b7c80b54','WW19.10':'3d628860900757ce8c7ecf3f7b611b5a6dc0c990e26a55287e25ff1c0d7f09ef'}
def image(raw,label):
    if hashlib.sha256(raw).hexdigest()!=EXPECTED[label]: raise ValueError('wrong official input '+label)
    assert raw[:8]==b'GARMINd\0'
    p=8; chunks=[]; headers=[]
    while p<len(raw):
        t,n=struct.unpack_from('<HH',raw,p);end=p+4+n;assert end<=len(raw)
        d=raw[p+4:end]
        if t==7:headers.append(struct.unpack_from('<H',d,2)[0])
        if t==0x2bd:chunks.append(d)
        if t==1:assert n==1 and sum(raw[:end])%256==0
        p=end
        if t==0xffff:assert n==0 and p==len(raw);break
    im=b''.join(chunks);assert sum(im)%256==0
    return im,headers

def addr(i):return i+0x2000 if i<0xfe000 else i-0xfe000+0x10060000

def main(apac,ww):
    with zipfile.ZipFile(ww) as z:
        files=[apac.read_bytes(),z.read('Instinct_1910Beta/System_Backdate_1901/GUPDATE.GCD'),z.read('Instinct_1910Beta/System_1910/GUPDATE.GCD')]
        print('Radio GUP3127.GCD in supplied WW archive:', any('gup3127.gcd' in f.lower() for f in z.namelist()))
    tables=[]
    for label,raw in zip(EXPECTED,files):
        im,h=image(raw,label)
        start=im.index(b'Init GAP Status')-7-103
        tab=im[start:start+31*103];assert len(tab)==31*103
        tables.append(tab)
        print(label,'SHA-256 PASS, main component headers',','.join(hex(x) for x in h))
        print('  31-record log table',hex(addr(start)), 'SHA256',hashlib.sha256(tab).hexdigest())
        for needle in (b'GUP3127.GCD',b'BLE/ANT/SNS'):
            i=im.index(needle);a=addr(i)
            refs=[hex(addr(m.start())) for m in re.finditer(re.escape(struct.pack('<I',a)),im) if m.start()%4==0]
            print(' ',needle.decode(),hex(a),'aligned literal candidates',','.join(refs) or 'none')
    for label,tab in zip(list(EXPECTED)[1:],tables[1:]):
        n=sum(tables[0][i:i+103]==tab[i:i+103] for i in range(0,len(tab),103))
        print('APAC vs',label,'identical log records',f'{n}/31')
    assert apac.read_bytes()==files[0]
    print('PASS no source change. Log equivalence is NOT ABI or idle BLE support evidence.')
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
