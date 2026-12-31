# PK-1 cross-image host/radio audit (2027-01-01 JST)

Actual local read-only analysis of owner-supplied APAC19.01 and Sensor Hub1.60.
Both exact SHA-256 values and 4 container rectifiers per input verified.
LLVM independently disassembled both images, followed by Python static
instruction checks; actual run in host_radio_result.txt. Run locally:
python passive_key/audit_host_radio.py Instinct_APAC_1901.gcd GUP3127.GCD

## New findings

Nine selected host-side request builders use the same message family and
common send routine. Their selectors match radio-side jump-table cases,
handler calls and SVC veneers; all nine handlers also have direct edges to
a common callback dispatcher. This establishes a candidate host-to-radio
control interface, beyond earlier radio-only log and SVC evidence.

Four radio outbound message families match the range accepted by a host
dispatcher; radio send edges and two host dispatcher caller edges checked.
Dynamic callback registration, delivery, synchronization, argument lifetime,
valid connection handles, custom UUID registration and exact S332 ABI
remain unverified. Candidate operation names are based on Nordic v5
headers. The checks are selected static edges, not full control-flow or
data-flow proofs. No hardware I/O or invocation of firmware functions.

## Gates and decisions

Preserve stock Sensor Hub 1.60; no need to develop a replacement BLE stack
as the initial approach. PK-1 static transport mapping advanced but not
passed: no real GATT exchange or idle wake/sleep demonstration.
PK-2 still open. Tesla official Model 3 manual supports owner-approved
phone/watch keys, but does not document an arbitrary third-party always-on
key implementation for this Garmin. Official vehicle-command issue 390
distinguishes passive authentication from explicit command responses.
Do not substitute auto-unlock or remote-drive commands for passive
authentication. Do not bypass enrollment, proximity checks or PIN to Drive.
References:
https://www.tesla.com/ownersmanual/model3/en_us/GUID-E004FAB7-1C71-448F-9492-CACF301304D2.html
https://github.com/teslamotors/vehicle-command/issues/390
https://developer.garmin.com/ant-program/nrf5-sdk/

Next decisive tests: establish host-side async event ownership, memory
lifetime, coexistence with stock sensors/phone, idle wake scheduling and
arbitrary vendor UUID capabilities. Before any real watch modifications,
independent recovery must be demonstrated and explicit approval obtained.
Initial runtime target should be a harmless lab BLE peer, not the vehicle.
Only then test owner-approved passive credential support with the target
vehicle stationary and a working backup key on hand. Ordinary BLE support
does not establish passive credential eligibility. No modified firmware,
credential, device data or proprietary binary committed. Existing backup
and all stock configurations unchanged; no repeat USB trials.
