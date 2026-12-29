# Candidate placement, static evidence (2026-12-29)

Actual local read-only comparison of exact APAC 19.01 and official WW 19.01/19.10.
All three input SHA-256 and container/image sums matched. APAC source unchanged.
APAC FF suffix 0xf1828..0xfffff = 59,352 bytes. WW19.10 FF suffix
0xf41ca..0xfffff = 48,694 bytes, consistent with upstream's working WW build
at 0xf41d0 / 0xfd700. WW evidence is not APAC hardware proof.

Candidate APAC window 0xf2000..0xf5fff (16,384 B), all FF. Compared to prior
research ELF allocated section total 13,454 B: nominal 2,930 B margin before
alignment and real firmware adapter. Not a flash erase-sector claim.

Raw scan across main internal and external image:
- APAC candidate: 1 halfword-aligned BL/B.W-like pattern, 25 aligned
  pointer-like words (including Thumb low-bit masking).
- WW 19.10 comparison window 0xf5000..0xf8fff: 1 pattern, 19 words.
- LLVM disassembly resolves APAC apparent branch at 0xd252c: it starts
  halfway through an LDR.W PC instruction at 0xd252a, not a real BL/B.W.
- 19/25 APAC words equal decimal 1,000,000 (0xf4240). Disassembly at
  0xa81c and 0xa832 shows one is loaded into R2 then stored as a scalar
  to [R3,#8], not dereferenced as a flash pointer. Other words: 997000 (1),
  998426 (1), 999999 (2), 1000003 (2). Other uses not fully resolved.
- Whole APAC FF suffix contains 516 aligned pointer-like words; WW19.10 513.
  Counts are heuristic, not confirmed references or absence of computed ones.

No proprietary image bytes distributed. Physical allocation, erase behavior,
permissions, APAC firmware ABI, scheduler, RAM headroom and independent
recovery remain unverified. Actual stock files were analyzed locally only.

Follow-up: bounded-address emulator relink added to existing public CI.
This maps only the 16 KiB candidate code window plus a synthetic return page,
and reuses the 21 pixel comparisons, six invalid inputs and register guards.
The candidate linker is research only: it does not link Garmin functions
or emit any patch/GCD. Results must be read from the new CI run.

Prior run #5 completed: 21/21 ARM pixel matches, 6/6 bad-input checks,
1192 B deepest observed stack write (not worst-case bound).
Verified visible backup: 179 files, 8,985,085 bytes. No repeat needed.
Release gate CLOSED. No APAC independent boot recovery verified.
