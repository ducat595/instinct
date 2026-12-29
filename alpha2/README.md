# APAC 19.01 container integrity rehearsal (2026-12-29)

Follow-up to alpha1. Run locally with the exact official stock file:
`python alpha2/verify_container.py /path/to/Instinct_APAC_1901.gcd`
(do not use Python -O, since this audit uses assertions).

Rebuilds the GCD container in RAM, validates all integrity fields, tests the
alpha1 no-op redirect in RAM, and reverses it. No file writing or device access.
Actual local results in result.txt. 28 bytes differ, including 7 instruction
bytes, 20 SHA-1 bytes and one image-sum byte. No change to version or force flag.
The rectifiers are rechecked and unchanged for this input. No installer emitted.

Recovery research: official APAC update procedure uses Garmin Express, with a
warning to back up data. See https://www.garmin.com.sg/products/wearables/instinct-gray/
Garmin's general troubleshooting page describes a reinstall after normal startup:
https://support.garmin.com/en-US/?faq=go5KxAipPX5nNaxdzwLcaA
Neither establishes recovery of corrupt main code on APAC 3273. A factory reset
clears user data, not a guaranteed rewrite of main firmware. Existing USB and
WebUpdater experiments remain valid; do not repeat them.

Release gate remains CLOSED. Rehearsed container integrity and reversibility
do not imply update acceptance or real recovery. No physical flash, downgrade,
forced update, or RGN conversion. An independent recovery path must be verified
before testing any modified firmware on the only working watch.
