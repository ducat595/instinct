#!/usr/bin/env python3
"""APAC container integrity rehearsal. RAM only, no firmware output or device access."""
import hashlib, struct, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'alpha1'))
from audit_alpha1 import stock, plan, SHA
H=0x2fa160
BASE=0x2000

def records(raw):
    assert raw[:8]==b'GARMINd\0'
    p=8
    while p<len(raw):
        t,n=struct.unpack_from('<HH',raw,p)
        assert p+4+n<=len(raw)
        yield p,t,n
        p+=4+n
        if t==0xffff:
            assert n==0 and p==len(raw)
            return
    raise ValueError('missing terminator')

def verify(raw, original, expected):
    rr=list(records(raw)); assert rr==list(records(original))
    im=b''.join(raw[p+4:p+4+n] for p,t,n in rr if t==0x2bd)
    assert im==expected and sum(im)%256==0
    assert hashlib.sha1(im[:H]).digest()==im[H:H+20]
    for p,t,n in rr:
        if t==1: assert n==1 and sum(raw[:p+5])%256==0
        elif t!=0x2bd: assert raw[p:p+4+n]==original[p:p+4+n]
    assert im[:0x70]==stock(original)[:0x70] # model/version unchanged
    return im

def repack(raw, im):
    """RAM-only checksum rehearsal; never writes to disk."""
    b=bytearray(raw); im=bytearray(im)
    im[H:H+20]=hashlib.sha1(im[:H]).digest()
    im[-1]=0; im[-1]=(-sum(im))&255
    at=0; allowed=set()
    for p,t,n in records(raw):
        if t==0x2bd:
            b[p+4:p+4+n]=im[at:at+n];at+=n
        elif t==1:
            b[p+4]=0;b[p+4]=(-sum(b[:p+5]))&255;allowed.add(p+4)
    assert at==len(im)
    return bytes(b),bytes(im),allowed

def main(path):
    raw=path.read_bytes(); im=stock(raw); changes,_=plan(im)
    rebuilt,base,_=repack(raw,im)
    assert rebuilt==raw and base==im
    print('PASS untouched APAC container rebuild is byte-identical (including all checksums)')
    scratch=bytearray(im);allow=set(range(H,H+20))|{len(im)-1}
    for addr,old,new in changes:
        at=addr-BASE;assert scratch[at:at+len(old)]==old
        scratch[at:at+len(new)]=new;allow.update(range(at,at+len(new)))
    rebuilt,edited,rects=repack(raw,scratch)
    verify(rebuilt,raw,edited)
    diff={i for i,(a,b) in enumerate(zip(im,edited)) if a!=b};assert diff<=allow
    file_diff={i for i,(a,b) in enumerate(zip(raw,rebuilt)) if a!=b}
    pos=0;file_allow=set(rects)
    for p,t,n in records(raw):
        if t==0x2bd:
            file_allow.update(p+4+i-pos for i in allow if pos<=i<pos+n);pos+=n
    assert file_diff<=file_allow
    print(f'PASS RAM-only routing rehearsal: {len(diff)} image bytes, {len(file_diff)} container bytes differ (including integrity fields)')
    print('PASS all non-main records, identity, version, force flag and region layout unchanged (except rectifier bytes)')
    print(f'Integrity SHA1 field changed bytes: {sum(i in diff for i in range(H,H+20))}; rectifiers changed: {len(file_diff&rects)}')
    for at in (next(p+4 for p,t,n in records(raw) if t==1), next(p+4 for p,t,n in records(raw) if t==0x2bd)):
        bad=bytearray(rebuilt);bad[at]^=1
        try:verify(bad,raw,edited)
        except AssertionError:pass
        else:raise AssertionError('corruption accepted')
    print('PASS corrupted rectifier and main payload rejected')
    restored=bytearray(edited)
    for addr,old,new in changes:
        at=addr-BASE;assert restored[at:at+len(new)]==new;restored[at:at+len(new)]=old
    undo,_,_=repack(rebuilt,restored)
    assert undo==raw and hashlib.sha256(undo).hexdigest()==SHA and path.read_bytes()==raw
    print('PASS reversal plus integrity repair returns exact official GCD SHA-256')
    print('STOP: no file emitted; no version/force change. Acceptance, executable area and independent hardware recovery remain unverified.')

if __name__=='__main__':main(Path(sys.argv[1]))
