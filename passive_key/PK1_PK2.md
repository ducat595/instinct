# PK-1 / PK-2 evidence update — 2026-12-30

Actual local three-image comparison: see radio_inventory_result.txt.
Run python passive_key/radio_inventory.py APAC.gcd Instinct_1910Beta.zip
without Python -O. All input hashes matched. 31 BLE-related log records
are byte-identical across APAC19.01, WW19.01, WW19.10. This establishes
only shared diagnostic definitions, not equivalent code or public GATT ABI.
Both regions refer to GUP3127.GCD and BLE/ANT/SNS. The supplied 19.10 ZIP
does not contain that separate file. Garmin forum reports 1.60 BLE/ANT/SNS
for Instinct 18.10 and earlier separate GUP3127 updates:
https://forums.garmin.com/outdoor-recreation/outdoor-recreation-archive/f/instinct/308115/instinct---18-10-public-release-candidate/1498565
https://forums.garmin.com/outdoor-recreation/outdoor-recreation-archive/f/instinct/170900/instinct---5-50-beta-release
Next useful input is official GUP3127.GCD 1.60, obtained from the
previously saved official update metadata. No radio or main code flashed.

Evidence for feasibility on OTHER Garmin models:
- WatchKey listing describes standalone BLE operation after NFC-approved
  enrollment, but explicitly requires keeping the app open:
  https://apps.garmin.com/en-US/apps/b0aafa16-2783-45de-86c4-c15d1386bd3c
- Keylo developer reports entry and driving on Instinct 3 Solar and
  2024 Model Y while the app stays open; not independent testing:
  https://www.reddit.com/r/Garmininstinct/comments/1w3hc5e
- Model 3 manual supports authorized phone and watch keys and normal
  key enrollment:
  https://service.tesla.com/docs/Public/OwnersManual/model3/en_us/GUID-E004FAB7-1C71-448F-9492-CACF301304D2.html

Neither app establishes first-generation Instinct support or background
passive operation. Do not treat foreground app as satisfying acceptance.
No need to migrate region just because log records match. Do not
use ordinary unlock/remote-drive commands or proximity heuristics as a
substitute for legitimate passive authentication. Preserve vehicle security,
PIN to Drive and owner-approved distinct credential enrollment.
PK-1/2 remain incomplete; PK-3/4/5 not passed. A real supported host-radio
interface, passive credential eligibility, secure storage, wake scheduling,
power budget and independent recovery are still required. No executable
firmware or vehicle credential generated. No physical device changes.
