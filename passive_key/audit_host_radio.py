#!/usr/bin/env python3
"""Read-only APAC host/radio cross-reference audit. No BLE or vehicle I/O.
The named operations are candidates based on Nordic v5 API numbering.
The test proves selected static instruction chains, not runtime callability.
"""
import hashlib
import struct
import sys
from pathlib import Path

HOST_SHA = '68d1dd338f7f1c07f993d56d0a9381382f055a0c532b3e5ee8df7776782e7def'
RADIO_SHA = '49014d096bf31952c4898e2df5f6a93be87547e57957ee528c0a1fa383bcfba1'

def require(ok, why):
    if not ok:
        raise ValueError(why)

def u16(b, p):
    return struct.unpack_from('<H', b, p)[0]

def extract(raw, sha, kind, size):
    require(hashlib.sha256(raw).hexdigest() == sha, 'wrong source hash')
    require(raw[:8] == b'GARMINd\0', 'bad magic')
    p = 8; chunks = []; rectifiers = 0; ended = False
    while p + 4 <= len(raw):
        t, n = struct.unpack_from('<HH', raw, p)
        end = p + 4 + n
        require(end <= len(raw), 'truncated TLV')
        if t == kind: chunks.append(raw[p+4:end])
        if t == 1:
            require(n == 1 and sum(raw[:end]) % 256 == 0, 'bad rectifier')
            rectifiers += 1
        p = end
        if t == 0xffff:
            require(n == 0 and p == len(raw), 'bad terminator')
            ended = True
            break
    im = b''.join(chunks)
    require(ended and rectifiers == 4 and len(im) == size, 'wrong layout')
    return im

def movw(b, p):
    a, z = struct.unpack_from('<HH', b, p)
    require(a & 0xfbf0 == 0xf240 and z & 0x8000 == 0, 'not MOVW')
    return ((z >> 8) & 15, ((a & 15) << 12) | (((a >> 10) & 1) << 11) | (((z >> 12) & 7) << 8) | (z & 255))

def call(b, p, base):
    a, z = struct.unpack_from('<HH', b, p)
    require(a & 0xf800 == 0xf000 and z & 0xd000 == 0xd000, 'not BL')
    s = (a >> 10) & 1
    imm = (s << 24) | ((1 ^ s ^ ((z >> 13) & 1)) << 23) | ((1 ^ s ^ ((z >> 11) & 1)) << 22) | ((a & 0x3ff) << 12) | ((z & 0x7ff) << 1)
    if s: imm -= 1 << 25
    return base + p + 4 + imm

# From independent local LLVM disassembly of the exact two stock files.
# These are static cross-reference checks only; do not invoke these addresses.
# name, request selector, host MOVS, host STRB, host BL, radio table case BL,
# radio handler start, radio SVC call, candidate veneer, response callback BL.
ROWS = [
    ('scan_start', 0x0b, 0xc8944, 0xc894c, 0xc8974, 0x3a3a0, 0x3dc84, 0x3dcf0, 0x3a758, 0x3dd18),
    ('scan_stop', 0x0c, 0xc8986, 0xc898a, 0xc89ac, 0x3a396, 0x3e77c, 0x3e796, 0x3a75c, 0x3e7bc),
    ('connect', 0x0d, 0xc89c0, 0xc89c8, 0xc89f0, 0x3a38c, 0x3e820, 0x3e8ba, 0x3a760, 0x3e8e0),
    ('primary_service_discover', 0x38, 0xca930, 0xca938, 0xca960, 0x3a12c, 0x40b44, 0x40b62, 0x3a770, 0x40b88),
    ('characteristic_discover', 0x3a, 0xca974, 0xca97c, 0xca9a4, 0x3a118, 0x40ca0, 0x40cde, 0x3a778, 0x40d04),
    ('descriptor_discover', 0x3b, 0xca9b8, 0xca9c0, 0xca9e8, 0x3a10e, 0x40d40, 0x40d7e, 0x3a77c, 0x40da4),
    ('read', 0x3e, 0xca9fc, 0xcaa04, 0xcaa2c, 0x3a0fa, 0x40e70, 0x40e96, 0x3a780, 0x40ebc),
    ('write', 0x40, 0xcaa38, 0xcaa3e, 0xcaaba, 0x3a0d6, 0x40f80, 0x40fe0, 0x3a788, 0x41006),
    ('hv_confirm', 0x41, 0xcaaf6, 0xcaafe, 0xcab26, 0x3a0ba, 0x41044, 0x41068, 0x3a78c, 0x4108e),
]

def verify(host, radio):
    # host image offset 0 maps to 0x2000; radio candidate 64-byte prefix removed.
    base = 0x2000
    require(movw(radio, 0x39e6c) == (3, 0x1982), 'radio family check')
    require(u16(radio, 0x39e70) == 0x4298, 'radio family compare')
    require(call(radio, 0x2e40e, 0) == 0x39e6c, 'radio top-level dispatch edge')
    require(radio[0x39e9c:0x39ea0] == bytes.fromhex('dfe813f0'), 'radio jump table instruction')
    for name, op, mov, store, send, case, handler, svc_call, veneer, callback in ROWS:
        a = u16(host, mov-base)
        require(a & 0xf800 == 0x2000 and a & 255 == op, name+' host selector')
        reg = (a >> 8) & 7
        hi, lo = struct.unpack_from('<HH', host, store-base)
        require(hi == 0xf88d and lo >> 12 == reg, name+' host header store')
        require(movw(host, send-base-4) == (0, 0x1982), name+' host family')
        require(call(host, send-base, base) == 0xc7978, name+' host common send edge')
        table_target = 0x39ea0 + 2*u16(radio, 0x39ea0+2*(op-1))
        require(table_target <= case < table_target+32, name+' radio selector route')
        require(call(radio, case, 0) == handler, name+' radio handler edge')
        require(call(radio, svc_call, 0) == veneer, name+' radio service edge')
        require(u16(radio, veneer) == (0xdf00 | (0x8a,0x8b,0x8c,0x94,0x96,0x97,0x9a,0x9c,0x9d)[[r[0] for r in ROWS].index(name)]) and u16(radio, veneer+2) == 0x4770, name+' SVC return veneer')
        require(call(radio, callback, 0) == 0x39494, name+' callback edge')
        print(name+': PASS host request selector/family + common send; radio table/handler/SVC/callback edges')

    # Independently observed return-family serializer and host dispatcher.
    for family, mov, send in ((0x1983,0x3a698,0x3a69e),(0x1984,0x3a540,0x3a544),
                              (0x1985,0x3a55c,0x3a560),(0x1986,0x3a50e,0x3a512)):
        require(movw(radio,mov)==(0,family),'radio return family')
        require(call(radio,send,0)==0x2e1d4,'radio return send edge')
    require(movw(host,0xc8808-base)==(3,0x1983) and movw(host,0xc8814-base)==(3,0x1986),'host return family range')
    require(all(u16(host,a-base)==0x4298 for a in (0xc880c,0xc8818)), 'host family comparisons')
    require(all(call(host,a-base,base)==0xc8808 for a in (0xcc84,0xce4a)), 'host dispatch caller edges')
    print('PASS 4 radio outbound families + corresponding host dispatch range and two caller edges')
    print('Return-path candidate only: dynamic callback registration, event payload and delivery not proven.')

def main(host_path, radio_path):
    hr = host_path.read_bytes(); rr = radio_path.read_bytes()
    host = extract(hr, HOST_SHA, 0x2bd, 3121664)
    radio = extract(rr, RADIO_SHA, 0x401, 449380)[64:]
    print('PASS both exact input SHA-256 and GCD container integrity')
    verify(host[:0xfe000], radio)
    for raw, sha, kind, size in ((hr,HOST_SHA,0x2bd,3121664),(rr,RADIO_SHA,0x401,449380)):
        damaged=bytearray(raw); damaged[100]^=1
        try: extract(damaged,sha,kind,size)
        except ValueError: pass
        else: raise AssertionError('damaged input accepted')
    print('PASS two deliberately altered source files rejected')
    require(host_path.read_bytes() == hr and radio_path.read_bytes() == rr, 'source changed')
    print('PASS 9/9 cross-image static chains; source files unchanged')
    print('No runtime transport or vehicle test; no firmware generated.')

if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
