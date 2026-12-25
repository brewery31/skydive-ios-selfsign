// Single writer. A reader samples once per session boundary.
// Only counters are shared, never the image or XPC payload.
#[derive(Default, Clone, Copy)]
struct Metrics { count:u64, bytes:u64, total:u64, first:u64, check:u64, retries:u64 }
static METRICS: std::sync::Mutex<Metrics> = std::sync::Mutex::new(
    Metrics { count:0, bytes:0, total:0, first:0, check:0, retries:0 }
);
#[unsafe(no_mangle)]
pub extern "C" fn skydive_capture_metric(index:u32) -> u64 {
    let Ok(m) = METRICS.lock() else { return 0; };
    match index {
        0 => m.count, 1 => m.bytes, 2 => m.total, 3 => m.first,
        4 => m.check, 5 => m.retries, _ => 0
    }
}
pub(super) fn retry() {
    if let Ok(mut m) = METRICS.lock() { m.retries += 1; }
}
pub(super) fn record(bytes:usize, total:u64, first:u64, check:u64) {
    if let Ok(mut m) = METRICS.lock() {
        m.count += 1;
        m.bytes += bytes as u64;
        m.total += total;
        m.first += first.min(total);
        m.check += check;
    }
}
