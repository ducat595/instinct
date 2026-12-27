//! Offline Cortex-M4 cross-build probe. No flash, hooks or Garmin ABI calls.
#![cfg_attr(target_os = "none", no_std)]
#[path = "../upstream/face.rs"]
#[allow(dead_code)]
mod face;
use core::{mem::{size_of,align_of},ptr,slice};

#[repr(C)]
pub struct FaceData {hour:u32,minute:u32,year:u32,month:u32,day:u32,battery:u32}
#[repr(C)]
struct Workspace { vals:face::Vals<'static>, scratch:face::Scratch }

#[no_mangle]
pub extern "C" fn ifc1_arm_workspace_size()->usize {size_of::<Workspace>()}
#[no_mangle]
pub extern "C" fn ifc1_arm_workspace_align()->usize {align_of::<Workspace>()}

// Retained in the synthetic ELF for target-specific RAM accounting.
#[cfg(target_os="none")]
#[used]
#[link_section=".apac_layout"]
static LAYOUT:[u32;6]=[size_of::<Workspace>() as u32,align_of::<Workspace>() as u32,
    size_of::<face::Vals>() as u32,size_of::<face::Scratch>() as u32,face::CANVAS as u32,2049];

// Link-only panic handler. NOT a recovery mechanism; never execute on a watch.
#[cfg(target_os="none")]
#[panic_handler]
fn panic(_:&core::panic::PanicInfo)->! { loop { core::hint::spin_loop(); } }

/// Unsafe: all buffers are caller-owned, valid, aligned where required and
/// nonoverlapping. Only call through the C preflight boundary. No device I/O.
#[no_mangle]
pub unsafe extern "C" fn ifc1_arm_render_ws(file:*const u8,n:usize,d:*const FaceData,
    pixels:*mut u8,work:*mut u8,capacity:usize)->i32 {
    if file.is_null() || d.is_null() || pixels.is_null() || work.is_null()
        || !(16..=32768).contains(&n) || capacity<size_of::<Workspace>()
        || (work as usize)%align_of::<Workspace>()!=0
        || (d as usize)%align_of::<FaceData>()!=0 {return 0;}
    let d=&*d;
    if d.hour>23 || d.minute>59 || !(2000..=2099).contains(&d.year)
        || !(1..=12).contains(&d.month) || d.day==0 || d.battery>100 {return 0;}
    let days=[31,28+(d.year%4==0) as u32,31,30,31,30,31,31,30,31,30,31];
    if d.day>days[(d.month-1) as usize] {return 0;}
    let file=slice::from_raw_parts(file,n);
    if face::check(file).is_none(){return 0;}
    let ws=work.cast::<Workspace>();
    // Explicit initialization on every draw; no dependence on previous data.
    ptr::addr_of_mut!((*ws).vals).write(face::Vals::new());
    ptr::addr_of_mut!((*ws).scratch).write(face::Scratch::new());
    let ws=&mut *ws;
    for (src,v) in [(face::HOUR24,d.hour),(face::MINUTE,d.minute),
        (face::YEAR,d.year),(face::MONTH,d.month),(face::DAY,d.day),
        (face::BATTERY,d.battery),(face::IS24H,1)] {ws.vals.set(src,v as i32);}
    ws.vals.set(face::WEEKDAY,(face::days_from_civil(d.year as i32,d.month as i32,d.day as i32)+4).rem_euclid(7));
    face::derive(&mut ws.vals);
    let px=&mut *(pixels as *mut [u8;face::CANVAS]);
    px.fill(0);
    let mut cv=face::Canvas::new(px);
    if face::render(file,&ws.vals,&mut cv,&mut ws.scratch).is_none() || cv.work>face::BUDGET {return 0;}
    1
}
