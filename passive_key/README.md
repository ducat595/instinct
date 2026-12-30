# Instinct Tesla Passive Key — feasibility milestone PK-0

## Acceptance criteria

Original Instinct APAC 006-B3273-00, stock 19.01 baseline; owner's Model 3.
Wearing the watch alone enables proximity-based entry and normal drive
authorization, without pressing watch buttons, a phone, a cloud service,
or a carried NFC card during daily use. Walk-away locking is a secondary
criterion. Initial enrollment must use a distinct, legitimate vehicle key
credential with owner approval using the normal vehicle enrollment flow.
Respect all vehicle authorization checks and settings, including PIN to Drive
if enabled. Never copy another key or bypass authentication/proximity checks.
Keep stock Japanese, settings and functions; no added cost. No watch or
vehicle configuration change without prior approval. No private key, VIN,
device backup, proprietary firmware or real vehicle logs in this public repo.

## Actual results

Run `python passive_key/audit_ble.py /path/to/Instinct_APAC_1901.gcd`
with the exact local official firmware (do not use Python -O). The actual
read-only audit passed on 2026-12-30; see audit_result.txt.
Fixed-length log records expose BTM initialization, GAP initialization,
connection handles, message queue, BLE event/characteristic identifiers and
Fit Link callbacks. NRF radio diagnostics are also present.
These are data addresses, NOT callable functions. No runtime tracing done.
One declared main component (0x2bd) in this GCD; separate radio firmware
and host-to-radio interface are not yet identified. Do not modify radio code.

Prior CPU tests were for drawing and are not BLE evidence; preserve them,
pause further watchface development. The existing backup and integrity
tools remain useful; no repeated USB or WebUpdater tests.

## External evidence and limits

- Garmin original Instinct manual documents Bluetooth sensor pairing:
  https://www8.garmin.com/manuals-apac/webhelp/instinct/JA-JP/GUID-5765C4A2-3822-45C2-BD1A-3F4573EDD3AE-433.html
  Sensor reconnection when starting an activity does not establish idle scanning.
- Independent teardown reports MAX32620 and nRF52832:
  https://garminrumors.com/teardowns/instinct-original/
  Chip identity is not verified for the user's actual unit.
- Tesla official BLE sample documents ordinary owner-approved key enrollment
  and explicit commands: https://github.com/teslamotors/vehicle-command/tree/main/examples/ble
- Tesla collaborator distinguishes passive-authentication messages from
  command responses: https://github.com/teslamotors/vehicle-command/issues/390
  Ordinary BLE command support is not proof of third-party passive phone-key
  support, nor of compatibility with the specific 2026 vehicle software.

## Gates

PK-1: determine whether existing host/radio interface can support arbitrary
BLE client operations and notifications while preserving stock phone/sensors.
PK-2: establish supported owner-approved passive credential mechanism and
whether current vehicle supports it (not just explicit commands).
PK-3: background wake/sleep, secure key storage, RNG, resource and battery
budget, authenticated interaction with a mock peer, fail-closed behavior.
PK-4: independent APAC firmware recovery and explicit approval before any
device changes. Still CLOSED.
PK-5: owner-approved vehicle enrollment and stationary controlled validation,
then real proximity, entry, normal drive authorization and walk-away tests.
No firmware output or vehicle enrollment yet. Feasibility remains unknown.
