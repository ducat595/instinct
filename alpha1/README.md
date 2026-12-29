# Ver.1.0-alpha1: offline routing audit (NOT installable)

## Design

The original APAC 19.01 stock renderer is not patched. The first proposed
experiment only redirects one paint call through a 4-byte unconditional tail
branch back to the original renderer. No new renderer, memory writes,
filesystem calls, changes to tick logic, editor, or boot/update code.
This tests a possible route, not an actual installation.

Only an in-memory main-image copy is edited. No GCD output, checksum repair,
version changes or device I/O. Use the exact locally held official
Instinct_APAC_1901.gcd. Run:
python alpha1/audit_alpha1.py /path/to/Instinct_APAC_1901.gcd

## Actual local test (2026-12-29)

- Exact APAC stock SHA-256, TLV roundtrip, 4 rectifiers, main image checksum,
  embedded SHA1: PASS.
- Paint 0x58496 and tick 0x57e5e both call stock renderer 0x67a04.
- In-memory paint redirection 0x58496 -> 0xf1828 -> 0x67a04:
  two 4-byte sites, 7 bytes differ. Original BL creates the same LR;
  B.W adds no stack frame. Tick and stock renderer untouched.
- Clang/LLD independently assembled and linked branches at those addresses;
  LLVM disassembly confirmed BL and B.W destinations and the same encodings.
- External image, startup/identity untouched; reverse restores original
  main image byte for byte. Five intentional old-byte/input corruptions
  rejected. Stock GCD source file remained unchanged.
- Approximate scan found zero branch-like or aligned pointer-like references
  to the first four bytes of the proposed FF area. This does NOT exclude
  computed references, reserved storage or hardware restrictions.

## Recovery evidence and decision

Device-side tests: normal USB storage recognized; Garmin USB GPS (091E:0003)
observed before transition to APAC mass storage (091E:0cc9). Normal WebUpdater
recognized Instinct apac, offered no additional update. With GPS key held at
USB attach, WebUpdater did not recognize the device. Do not repeat these tests.
A USB VID/PID is not proof of a functioning bootloader recovery protocol.
No successful APAC recovery from boot failure established.
Stock APAC19.01 file is preserved, but normal same-version reinstall and
bootloader recovery are NOT verified. Do not use overseas GCD or RGN as a fix.

Release gate stays CLOSED: real executable flash allocation, update acceptance
and independent recovery are unknown. Offline reversibility is not device
recoverability. No flash permission, no installation-ready artifact.
