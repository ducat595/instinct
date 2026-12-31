# PK-1 radio application call inventory (2026-12-31)

Actual local test on the supplied official GUP3127.GCD 1.60:
python passive_key/audit_radio_calls.py /path/to/GUP3127.GCD
See radio_calls_result.txt. Exact SHA-256, 4 rectifiers and candidate
application vector table verified. The 9 selected SVC-return veneers are
present uniquely in the application candidate region, with 12 BL-like
references in total. Independent local LLVM Thumb disassembly shows the
same direct call counts. This is stronger evidence than log strings or
SoftDevice feature lists alone. It remains static analysis: data may be
misidentified as instructions; call reachability has not been established.

Candidate function naming uses the public Nordic S132 5.0.0 API headers
(ble_ranges.h, ble_gap.h, ble_gattc.h):
https://github.com/NordicSemiconductor/nRF5-SDK-for-Mesh/tree/master/external/softdevice/s132_5.0.0/s132_nrf52_5.0.0_API/include
The radio metadata identifies S332 5.0.1, not S132. ABI equivalence
is an inference, not a verified exact S332 API match.
Garmin confirms S332 supports central and peripheral roles:
https://developer.garmin.com/ant-program/nrf5-sdk/

Local disassembly of selected candidate call paths shows argument
processing, return-code handling and a shared callback dispatcher.
This suggests radio application code uses more than just a linked stack.
The source of these requests (host, radio internal task or both) and
the radio-to-host notification route remain unresolved. Do not invoke
candidate functions or infer a transport ABI from these counts.

Tesla's public project confirms passive authentication is distinct from
ordinary signed command replies:
https://github.com/teslamotors/vehicle-command/issues/390
https://github.com/teslamotors/vehicle-command/blob/main/pkg/protocol/protocol.md
This is not proof of supported passive key eligibility on the target car.

Next gate: establish the host request/event interface, independent radio
connection availability during idle, custom UUID access and legitimate
owner-approved passive credential support. No radio replacement planned.
No private key, vehicle command, proprietary firmware, patched GCD,
or device configuration change. Prior backups remain valid.
Release gate CLOSED. No claim of a working passive key.
