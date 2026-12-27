#!/usr/bin/env python3
"""Independent documented IFC1 fixtures; not upstream .FACE sample files."""
import ctypes as c, pathlib, struct as s, subprocess, random
ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'out';OUT.mkdir(exist_ok=True)
subprocess.run(['cc','-shared','-fPIC','-O2','-Wall','-Wextra','-Werror','face.c','ifc1_bridge.c','-o',str(OUT/'libgate.so')],cwd=ROOT,check=True)
gate=c.CDLL(str(OUT/'libgate.so'));gate.ifc1_preflight.argtypes=[c.POINTER(c.c_uint8),c.c_size_t];gate.ifc1_preflight.restype=c.c_int

def valid(b):return bool(gate.ifc1_preflight((c.c_uint8*len(b)).from_buffer_copy(b),len(b)))
def op(code,fmt,*v):
    b=s.pack('<'+fmt,*v);return bytes([code,len(b)+2])+b

def file(ops,assets=b''):
    ops+=b'\0'*(-len(ops)%4)
    return b'IFC1'+s.pack('<HHII',1,16,len(ops),16+len(ops)+len(assets))+ops+assets

def change(b,off,fmt,val):
    b=bytearray(b);s.pack_into('<'+fmt,b,off,val);return bytes(b)

rect=op(1,'hhHHBB',0,49,128,79,1,0)
fixtures={1:file(rect),2:file(op(2,'hhHHBBI',1,50,8,2,0,0,32),b'\x80\x40'),
3:file(op(3,'hhBBBBBBII',1,50,0,0,5,0,1,0,36,49),s.pack('<BbBB',1,0,1,0)+s.pack('<BBHI',65,1,0,48)+b'\x80A\0'),
4:file(op(4,'hhBBBBBBBB',1024,1024,0,1,32,0,24,8,0,0)),
5:file(op(5,'hhBBBBhhBBHBB',1024,1024,32,35,12,8,0,360,0,1,0,0,0)),
6:file(op(6,'hhHHBBhhBB',0,50,50,10,24,0,0,100,1,0)),
7:file(op(7,'BBhH',24,0,0,len(rect))+rect),
8:file(op(8,'BBI',0,2,24),b'A\0B\0'),
9:file(op(9,'BBHI',0,5,65535,28),b'Hello\0'),
10:file(op(10,'hhHHBBhhBBII',1,50,8,1,0,24,0,100,2,0,44,45),b'\x80\x40'),
11:file(op(11,'hhBBBBHh',1024,1024,0,1,30,16,0,0)),
12:file(op(12,'I',128))}
for k,b in fixtures.items():assert valid(b),k
print('PASS 12 independently constructed opcode fixtures with valid resource references')
# Mutations targeting specific, not arbitrary, semantics.
cases=[('bitmap header pointer',2,28,'I',16),('bitmap past end',2,28,'I',33),('bitmap oversize',2,22,'H',65535),('bitmap invalid mode',2,26,'B',4),
('font header pointer',3,28,'I',0),('font table truncated',3,38,'B',255),('glyph pointer before data',3,44,'I',16),('glyph width past end',3,41,'B',255),('literal unterminated',3,50,'B',65),('literal missing',3,32,'I',0),
('if target odd',7,22,'H',1),('if target mid-op',7,22,'H',2),('if target past ops',7,22,'H',65534),('if condition invalid',7,19,'B',6),
('string table pointer invalid',8,20,'I',0),('string table count exceeds data',8,19,'B',3),('string table unterminated',8,27,'B',65),
('inset literal pointer',9,22,'I',16),('frame count mismatch',10,32,'B',3),('frame pointer beyond end',10,38,'I',46),('frame invalid wrap',10,33,'B',2),
('rect ink invalid',1,26,'B',3),('bar direction invalid',6,27,'B',4),('dot ink invalid',11,23,'B',3)]
for name,k,off,fmt,val in cases:assert not valid(change(fixtures[k],off,fmt,val)),name
print(f'PASS {len(cases)} targeted malformed resource, enum and branch tests')
# Two overlapping/nested forward branches both end exactly at the next valid record.
inner=op(7,'BBhH',24,0,0,len(rect))+rect
nested=file(op(7,'BBhH',24,0,0,len(inner))+inner+rect)
assert valid(nested)
print('PASS nested conditional skips to shared opcode boundary')
# Mutate an otherwise valid file rather than only random magic bytes.
r=random.Random(1901);accepted=0
for _ in range(50000):
    b=bytearray(r.choice(tuple(fixtures.values())))
    for _ in range(r.randrange(1,5)):b[r.randrange(len(b))]=r.randrange(256)
    accepted+=valid(b)
print(f'PASS 50,000 structured mutations completed ({accepted} structurally accepted, not a renderer-safety claim)')
