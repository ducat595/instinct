# Ver.0.8 ARM research build (non-installable)

Ver.0.7 host CI #2 passed 7 samples / 21 comparisons:
https://github.com/ducat595/instinct/actions/runs/52125682966

This step uses the same pinned upstream renderer, with Vals and Scratch in
caller-owned workspace. It performs a real ARM Cortex-M4 soft-float Thumb
cross-build and synthetic link, and logs section sizes and ARM type sizes.
No firmware API calls, device I/O, hooks, GCD generation or downloadable ARM
binary. The synthetic ELF is discarded with the CI runner.

Public standard Ubuntu runner; one automatic run on changes under arm/ or the
ARM workflow, manual dispatch also supported. No periodic schedule. The original
host workflow is unchanged. No private files or credentials required.

APAC 3273 / 19.01 observed FF tail: 59352 bytes. This is NOT proof of usable
flash. Candidate firmware symbols remain unapproved. The renderer's workspace
does not establish available device heap or stack. Temporary initialization,
upstream call depth, live data ABI, firmware loader, fallback and recovery still
require verification. The link-only panic handler is deliberately NOT a runtime
crash guard. Never install this code on an Instinct.

Run locally: python3 arm/test_workspace.py; rustup target add thumbv7em-none-eabi;
sh arm/build.sh. Requires Linux, Rust, Clang, LLD, Python and network for pinned
public upstream inputs.
