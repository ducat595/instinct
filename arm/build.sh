#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
test -f upstream/face.rs || python3 fetch_upstream.py
mkdir -p out/arm
rustc --edition 2021 --target thumbv7em-none-eabi --crate-type staticlib \
  -C opt-level=z -C panic=abort -C codegen-units=1 -C lto=fat -C overflow-checks=on \
  arm/renderer.rs -o out/arm/libresearch.a
for src in face.c ifc1_bridge.c arm/prepare.c arm/memory.c arm/lifecycle.c arm/apac_candidate.c; do
  obj="out/arm/$(basename "$src" .c).o"
  clang --target=arm-none-eabi -mcpu=cortex-m4 -mthumb -Os -ffreestanding -fno-builtin \
    -ffunction-sections -fdata-sections -fstack-usage -DIFC1_NO_STACK_WRAPPERS -c "$src" -o "$obj"
done
# The runner may not ship standalone ld.lld; rustup provides its own LLD.
if command -v ld.lld >/dev/null 2>&1; then
  set -- ld.lld
else
  host="$(rustc -vV | sed -n 's/^host: //p')"
  linker="$(rustc --print sysroot)/lib/rustlib/$host/bin/rust-lld"
  test -x "$linker"
  set -- "$linker" -flavor gnu
fi
"$@" -T arm/probe.ld --gc-sections --no-undefined \
  -Map=out/arm/probe.map -o out/arm/probe.elf out/arm/face.o out/arm/ifc1_bridge.o \
  out/arm/prepare.o out/arm/memory.o out/arm/lifecycle.o out/arm/libresearch.a
readelf -h out/arm/probe.elf
python3 arm/measure.py out/arm/probe.elf
echo 'C individual stack frames (not full stack usage):'
cat out/arm/*.su
echo 'PASS compile-only APAC ABI candidate (not linked, not executed).'
readelf -h out/arm/apac_candidate.o
echo 'PASS synthetic ARM link. No GCD, binary image, or device operations.'
