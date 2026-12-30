# Sensor Hub 1.60: PK-1 radio inventory, 2026-12-31

The owner provided official GUP3127.GCD. Actual read-only execution:
python passive_key/inspect_sensorhub.py /path/to/GUP3127.GCD
See sensorhub_inspection.txt. Exact 453544-byte size, official MD5 and
locally computed SHA256 match. 7 type-0x401 chunks, 449380 bytes joined,
4 valid container rectifiers, embedded B3127 identity. No main-image sum
assumption imported from APAC GCD. Two altered inputs rejected.

A 64-byte prefix is inferred from the two vector tables and Nordic's
standard metadata location. At candidate radio address 0x3000 the info
structure has the expected magic 0x51b1e5db, sd_id=332, version integer
5000001 (5.0.1), FWID 0x00a2, declared size 0x2d000 (184320 bytes).
The metadata is consistent with Nordic S332, not a sensor-only program.
This is static file evidence, not a runtime hardware probe.

References:
- Nordic information structure: https://docs.nordicsemi.com/r/bundle/sds_s115/page/sds/s1xx/sd_info_structure/sd_info_structure.html
- Nordic support, metadata magic and ID: https://devzone.nordicsemi.com/f/nordic-q-a/31151/what-are-the-magic_number-firmware_id-and-sd_id-fields-in-softdevice-information-structure
- Nordic S332: https://www.nordicsemi.com/Products/Development-software/S332-ANT
- Garmin SDK table, S332 central and peripheral: https://developer.garmin.com/ant-program/nrf5-sdk

S332 supports concurrent ANT and BLE central/peripheral roles. This makes
a radio replacement unnecessary as an initial research strategy. It does
NOT demonstrate that the stock Garmin host exposes arbitrary GATT,
idle reconnection, or compatible vehicle authentication. The actual
watch's installed binary is not independently read back.

Decision: prefer preserving both stock APAC19.01 and Sensor Hub1.60.
PK-1 remains open: host-side interface and availability during idle.
PK-2 remains open: legitimate vehicle-supported passive key enrollment.
No radio patch, watch patch, real credential, or vehicle access.
No firmware binary distributed. No repeat USB or backup checks.
