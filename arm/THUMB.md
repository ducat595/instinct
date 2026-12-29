# ARM instruction execution (offline)

Runs the already linked ARM research ELF in Unicorn with Cortex-M4 and
Thumb/M-profile mode. Compares the complete packed bitmap for the seven
pinned upstream samples and three value sets, checks six invalid input cases,
callee-saved registers, stack restoration and buffer guards. Reports deepest
observed stack write, not a complete upper bound. Code and input buffers
are read-only in the emulator; no real firmware is loaded. Synthetic
addresses and peripherals are not APAC memory allocation or hardware ABI.

Recovery gate remains closed: normal USB backup completed (179 files,
8,985,085 bytes, stock SHA-256 verified). No actual recovery from damaged
main firmware established. APAC 19.01 is not the WW 19.10 device. Official
APAC Express instructions and general troubleshooting do not establish
a preboot rewrite; see recovery/README.md. Do not perform further repeated
USB or WebUpdater trials, and do not install synthetic ELF on the watch.
