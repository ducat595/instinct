# APAC recovery evidence and read-only backup (2026-12-29)

Target: initial Instinct APAC 006-B3273-00, 19.01.
Release gate remains CLOSED. No flashable file or installation command.

## New evidence: forced USB mass storage is not necessarily preboot

Garmin forum procedure "Forcing a Garmin to mount as a drive" specifically
mentions holding GPS for Instinct and allowing about 45 seconds to mount:
https://forums.garmin.com/outdoor-recreation/outdoor-recreation-archive/f/fenix-6-series/292549/fenix-6x-sapphire-boot-loop---any-new-tipps/1412774

The observed transition 091E:0003 -> 091E:0CC9 took 46 seconds, consistent
with this procedure. The transition on a functioning watch does not prove
independent bootloader recovery. Normal WebUpdater found the APAC watch but
offered no additional update; held-GPS WebUpdater discovery failed. Do not
repeat those tests. No verified APAC RGN/Updater.exe recovery found.
A Fenix 5 Plus procedure is not proof of compatibility with APAC Instinct.

Garmin support distinguishes file removal/reinstallation when the volume is
accessible from other failure modes:
https://support.garmin.com/en-US/?faq=go5KxAipPX5nNaxdzwLcaA
Do not delete folders or reinstall on this functioning watch merely to test.
APAC manual distinguishes configuration reset and data deletion:
https://www8.garmin.com/manuals-apac/webhelp/instinct/JA-JP/GUID-710839F9-5D53-4370-9D4A-1D796636C480-9875.html
Neither reset is a guaranteed firmware restore.

## Read-only backup helper

Run backup_instinct.py using Python 3 on Windows. Defaults: stock file
Downloads/Instinct-APAC/Instinct_APAC_1901.gcd and local backup directory
Downloads/Instinct-APAC/Backups. Optional --drive, --stock, --dest.
Checks the XML model and exact known stock SHA-256, copies visible GARMIN
files, compares source and destination SHA-256 manifests and retains an
untouched stock copy. New destination folder each time. No watch writes.
Do not upload the backup: it may contain personal activity data.
A verified filesystem backup is NOT a dump of internal flash or a proven
means to restore hidden fonts, bootloader, or all device settings.

Actual local test: mock APAC volume + actual stock GCD: PASS (2 files);
wrong model, incorrect stock hash, destination inside mock device: rejected.
Windows auto-discovery and copying real watch files are not yet tested.
No raw flash, modified GCD, or device identifiers are included.

## Next decision

Verify the actual USB-visible backup. Then determine whether there is an
independent recovery path for corrupted main code. If no such path can be
established, an install on the only working watch remains an unbounded
hardware risk; software verification alone cannot remove that risk.
