#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
# Existing objects from successful build.sh, no recompile, no binary or GCD.
if command -v ld.lld >/dev/null 2>&1; then
  set -- ld.lld
else
  host="$(rustc -vV | sed -n 's/^host: //p')"
  set -- "$(rustc --print sysroot)/lib/rustlib/$host/bin/rust-lld" -flavor gnu
fi
"$@" --defsym=RESEARCH_BASE=0x000f2000 -T arm/probe.ld --gc-sections --no-undefined \
 -Map=out/arm/candidate.map -o out/arm/probe.elf out/arm/face.o out/arm/ifc1_bridge.o \
 out/arm/prepare.o out/arm/memory.o out/arm/lifecycle.o out/arm/libresearch.a
python3 -u arm/test_thumb.py 0x000f2000
