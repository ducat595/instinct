#!/usr/bin/env python3
"""Read-only inventory of the exact official Instinct Sensor Hub 1.60 file."""
import hashlib
import struct
import sys
from pathlib import Path

EXPECTED = '49014d096bf31952c4898e2df5f6a93be87547e57957ee528c0a1fa383bcfba1'
MD5 = 'ca8c61e77bb0415c90b1ede905e3ccc8'

def require(ok, message):
    if not ok:
        raise ValueError(message)

def inspect(raw):
    require(len(raw) == 453544 and hashlib.md5(raw).hexdigest() == MD5
            and hashlib.sha256(raw).hexdigest() == EXPECTED, 'wrong input')
    require(raw[:8] == b'GARMINd\0', 'bad magic')
    p = 8
    headers, chunks = [], []
    rectifiers = 0
    ended = False
    while p + 4 <= len(raw):
        kind, size = struct.unpack_from('<HH', raw, p)
        end = p + 4 + size
        require(end <= len(raw), 'truncated TLV')
        data = raw[p+4:end]
        if kind == 1:
            require(size == 1 and sum(raw[:end]) % 256 == 0, 'invalid rectifier')
            rectifiers += 1
        if kind == 7: headers.append(data)
        if kind == 0x401: chunks.append(data)
        p = end
        if kind == 0xffff:
            require(size == 0 and p == len(raw), 'bad terminator')
            ended = True
            break
    require(ended and rectifiers == 4 and len(headers) == 1 and len(chunks) == 7, 'unexpected record layout')
    require(headers[0] == bytes.fromhex('0100010464db0600'), 'unexpected header')
    image = b''.join(chunks)
    require(len(image) == 449380 and image[10:20] == b'006B312700', 'image identity')
    # 64-byte prefix inferred from vector tables and standard Nordic info offset.
    candidate = image[64:]
    v0 = struct.unpack_from('<II', candidate, 0)
    v1 = struct.unpack_from('<II', candidate, 0x1000)
    require(v0 == (0x20000400, 0x8e9) and v1 == (0x200017f8, 0x2b5c9), 'unexpected vectors')
    info, magic, size, fw, sd, version = struct.unpack_from('<6I', candidate, 0x3000)
    require(info & 0x7f == 44 and magic == 0x51b1e5db and size == 0x2d000, 'unexpected SoftDevice info')
    require((fw & 0xffff, sd, version) == (0xa2, 332, 5000001), 'unexpected SoftDevice identity')
    return {'records': len(chunks), 'rectifiers': rectifiers, 'image_bytes': len(image),
            'candidate_offset': 64, 'sd_id': sd, 'version': f'{version//1000000}.{version//1000%1000}.{version%1000}',
            'fwid': hex(fw & 0xffff), 'sd_size': size}

def main(path):
    raw = path.read_bytes()
    print('PASS exact size, Garmin MD5, SHA-256, TLV layout and rectifiers') if inspect(raw) else None
    for k, v in inspect(raw).items(): print(f'{k}: {v}')
    for bad in (raw[:-1], raw[:100] + bytes([raw[100]^1]) + raw[101:]):
        try: inspect(bad)
        except ValueError: pass
        else: raise AssertionError('altered file accepted')
    require(path.read_bytes() == raw, 'source changed')
    print('PASS two altered input cases rejected; source unchanged')
    print('No output firmware or device access. Radio stack capability is not host API accessibility.')

if __name__ == '__main__': main(Path(sys.argv[1]))
