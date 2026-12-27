# APAC 19.01 integration and release gate

Target: 006-B3273-00 / 19.01 ONLY. Input SHA-256
68d1dd338f7f1c07f993d56d0a9381382f055a0c532b3e5ee8df7776782e7def.
Stock APAC bytes locally inspected, no stock binaries in this repository.

## Static evidence (not runtime ABI proof)

- Stock renderer at 0x00067a04, first instruction push.w r4-r11,lr, then vpush d8; stack subtraction 0xcc. Calls from paint 0x58496 and tick 0x57e5e both verified BL to this address. Paint prepares r0=state+0xa, r1=state+0x18. Tick retains its own post-render mode-2 check and compares packed time. Do not port WW tick/page hooks or write state padding.
- GET_DC 0x49818, FILL_RECT 0x101ba96c, THEME_PP 0x3cf78, SETTINGS 0x20002458, TIME_NOW 0x10188d88, TIME_CONV 0x101886ec, BATTERY 0x195b0. Prior static candidates; compile-only adapter exposes them, no live calls tested.
- F_EXISTS 0x96c04, F_OPEN 0x96f28, F_READ 0x971e0, F_CLOSE 0x96ae0. F_OPEN disassembly shows input flag bit 5 used for FatFs read. Return/EOF semantics and concurrent storage behavior still unverified.
- F_WRITE candidate 0x97524. No verified durable commit or absence/error discrimination; no real writer enabled. Candidate cannot activate a new face. Actual FAT power-loss semantics cannot be established from host readback.
- 0xF1828..0xFFFFF observed FF bytes, 59352 B; not proof of reserved executable space.
- Upstream Rust 0.8 synthetic link: file-backed sections 12622 B; buffers 5561 B plus file and stack, max face totals 38329 B before stack/allocator. Run https://github.com/ducat595/instinct/actions/runs/52126594267.

## Minimal release scope

Keep Japan firmware, language/font files, settings, stock page/timer/editor and all stock modules.
Watch face only at first; custom notification/navigation/page hooks and own-inset behavior deferred.
Host renderer presently supplies time/date/battery only; other value slots are unavailable.
No assumption that stock APAC recovery accepts a modified GCD. Do not change model/version
or force flags to bypass a regional check. No patched GCD generated.

## Hard release blockers

1. Determine actual APAC writable executable region, CPU memory permissions and UI-task
   stack/heap headroom. Static FF and host ELF size are insufficient.
2. Validate APAC hook ABI, stock-return behavior, editor/mode guards, screen geometry,
   current-time and filesystem calls on device. Candidate is not invoked.
3. Establish durable crash marker writes, OFF handling, watchdog/fault recovery, and
   restore stock if drawing fails; first-activation marker does not catch later crashes.
4. Verify independent model-correct recovery path for APAC 3273/19.01 before installation.
   WW backdate/loader must not be used as APAC recovery. Do not test flashing until explicit consent.
5. Confirm Japanese, stock sensor/GPS/activity/Bluetooth/sync functions on actual hardware.

No hardware-ready or installation claim. This is a host-tested pipeline and a separately
compiled candidate ABI translation unit, not a deployable firmware.
