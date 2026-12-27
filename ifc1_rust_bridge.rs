// Host integration adapter for the pinned upstream renderer, not watch code.
#[path = "upstream/face.rs"]
#[allow(dead_code)]
mod face;
#[repr(C)]
pub struct FaceData {hour:u32,minute:u32,year:u32,month:u32,day:u32,battery:u32}
#[no_mangle]
pub unsafe extern "C" fn ifc1_rust_render(file:*const u8,n:usize,d:*const FaceData,pixels:*mut u8)->i32 {
    if file.is_null() || d.is_null() || pixels.is_null() || !(16..=32768).contains(&n) {return 0;}
    let d=&*d;
    if d.hour>23 || d.minute>59 || !(2000..=2099).contains(&d.year) || !(1..=12).contains(&d.month) || d.day==0 || d.battery>100 {return 0;}
    let days=[31,28+(d.year%4==0) as u32,31,30,31,30,31,31,30,31,30,31];
    if d.day>days[(d.month-1) as usize] {return 0;}
    let file=core::slice::from_raw_parts(file,n);
    if face::check(file).is_none(){return 0;}
    let mut vals=face::Vals::new();
    for (src,v) in [(face::HOUR24,d.hour),(face::MINUTE,d.minute),(face::YEAR,d.year),(face::MONTH,d.month),(face::DAY,d.day),(face::BATTERY,d.battery),(face::IS24H,1)] {vals.set(src,v as i32);}
    vals.set(face::WEEKDAY,(face::days_from_civil(d.year as i32,d.month as i32,d.day as i32)+4).rem_euclid(7));
    face::derive(&mut vals);
    let px=&mut *(pixels as *mut [u8;face::CANVAS]);
    px.fill(0);
    let mut cv=face::Canvas::new(px);
    let mut scratch=face::Scratch::new(); // host stack only; not approved for watch stack
    if face::render(file,&vals,&mut cv,&mut scratch).is_none() || cv.work>face::BUDGET {return 0;}
    1
}
