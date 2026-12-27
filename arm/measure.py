#!/usr/bin/env python3
"""Read ELF32 little-endian ARM section headers without third-party dependencies."""
import pathlib,struct,sys
b=pathlib.Path(sys.argv[1]).read_bytes()
assert b[:6]==b'\x7fELF\x01\x01' and struct.unpack_from('<H',b,18)[0]==40,'not ELF32 ARM'
off=struct.unpack_from('<I',b,32)[0]
entsize,count,strings=struct.unpack_from('<HHH',b,46)
assert entsize==40 and count>0
sections=[struct.unpack_from('<10I',b,off+i*entsize) for i in range(count)]
st=sections[strings]; names=b[st[4]:st[4]+st[5]]
total=ram=0;layout=None
for s in sections:
 name=names[s[0]:].split(b'\0',1)[0].decode()
 if s[2]&2:
  print(f'{name:22} {s[5]:6} bytes')
  if s[1]!=8:total+=s[5]
  if s[2]&1:ram+=s[5]
 if name=='.apac_layout':
  assert s[5]==24
  layout=struct.unpack_from('<6I',b,s[4])
assert layout is not None
work,align,vals,scratch,pixels,gate=layout
assert pixels==2048 and gate==2049 and work>=vals+scratch
assert align>0 and align&(align-1)==0
print('PASS ELF32 ARM layout measurement')
print(f'Allocated file-backed sections: {total} B (includes probe metadata, excludes alignment gaps)')
print(f'Writable static sections: {ram} B')
print(f'Rust workspace: {work} B, alignment {align}, Vals {vals}, Scratch {scratch}')
print(f'Bitmap {pixels} B, validator {gate} B, caller buffers subtotal {work+pixels+gate} B')
print(f'With max 32768 B FACE: {work+pixels+gate+32768} B plus stack, allocator and other firmware overhead')
print('Existing APAC FF tail observation: 59352 B; NOT an approved flash partition.')
print(f'Arithmetic margin against that observation only: {59352-total} B')
print('No runtime RAM availability, stack high-water, placement or recovery verified.')
