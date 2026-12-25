"""Patch only the disposable native build copy after upstream checks."""
from pathlib import Path
p = Path('Rust/DeviceHubFFI/src/protocol.rs')
s = p.read_text()
def replace(before, after):
    global s
    assert s.count(before)==1, before
    s=s.replace(before,after)
replace('async fn verify_developer_readiness(', '''use std::sync::atomic::{AtomicU32, Ordering};
static MI_STEP: AtomicU32 = AtomicU32::new(0);
static MI_RETRY: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
#[unsafe(no_mangle)]
pub extern "C" fn skydive_readiness_retry() -> bool { MI_RETRY.load(Ordering::Relaxed) }

#[unsafe(no_mangle)]
pub extern "C" fn skydive_readiness_step() -> u32 { MI_STEP.load(Ordering::Relaxed) }
#[unsafe(no_mangle)]
pub extern "C" fn skydive_readiness_only() -> bool {
    std::env::var("SKYDIVE_DDI_TEST").as_deref() == Ok("1")
}
async fn verify_developer_readiness(''')
replace('    let service_name = ImageMounter::rsd_service_name();','''    MI_STEP.store(1, Ordering::Relaxed);
    let service_name = ImageMounter::rsd_service_name();''')
replace('    match tokio::time::timeout(\n        DEVELOPER_READINESS_TIMEOUT,\n        image_mounter.query_developer_mode_status()', '''    MI_STEP.store(2, Ordering::Relaxed);
    match tokio::time::timeout(
        DEVELOPER_READINESS_TIMEOUT,
        image_mounter.query_developer_mode_status()''')
replace('    match tokio::time::timeout(\n        DEVELOPER_READINESS_TIMEOUT,\n        image_mounter.image_is_present', '''    MI_STEP.store(3, Ordering::Relaxed);
    match tokio::time::timeout(
        DEVELOPER_READINESS_TIMEOUT,
        image_mounter.image_is_present''')
replace('    let readiness = verify_developer_readiness(&mut adapter, &mut handshake).await?;', '''    MI_RETRY.store(false, Ordering::Relaxed);
    let readiness = match verify_developer_readiness(&mut adapter, &mut handshake).await {
        Err(failure) if failure.retryable && failure.code == "developer_image_connection_failed" => {
            MI_RETRY.store(true, Ordering::Relaxed);
            tokio::time::sleep(Duration::from_millis(500)).await;
            verify_developer_readiness(&mut adapter, &mut handshake).await?
        }
        result => result?,
    };
    MI_STEP.store(4, Ordering::Relaxed);
    if skydive_readiness_only() {
        return emitter.phase(DhConnectionPhase::Ready, DhSessionState::Completed);
    }''')
p.write_text(s)

# Report only presence of the four required entries, never addresses or metadata.
rsd = Path("Vendor/idevice/idevice/src/services/rsd.rs")
src = rsd.read_text()
needle = '        // Parse available services'
assert src.count(needle) == 1
src = src.replace(needle, '''        let offered = [
            "com.apple.coredevice.hid.universalhidservice",
            "com.apple.coredevice.hid.indigo",
            "com.apple.coredevice.devicecontrol",
            "com.apple.coredevice.screencaptureservice",
        ].iter().enumerate().fold(0u32, |bits,(i,name)| {
            bits | ((services_dict.contains_key(*name) as u32) << i)
        });
        OFFERED.store(offered, std::sync::atomic::Ordering::Relaxed);
''' + needle)
rsd.write_text(src + '''
static OFFERED: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(0);
pub fn offered_services() -> u32 { OFFERED.load(std::sync::atomic::Ordering::Relaxed) }
''')
replace('static MI_STEP: AtomicU32', '''static MI_SERVICES: AtomicU32 = AtomicU32::new(0);
#[unsafe(no_mangle)]
pub extern "C" fn skydive_service_flags() -> u32 { MI_SERVICES.load(Ordering::Relaxed) }
static MI_STEP: AtomicU32''')
replace('    MI_RETRY.store(false, Ordering::Relaxed);', '''    let available = [UNIVERSAL_HID_SERVICE, INDIGO_HID_SERVICE, ORIENTATION_SERVICE, SCREENSHOT_SERVICE]
        .iter().enumerate().fold(0u32, |bits,(i,name)| bits | ((handshake.services.contains_key(*name) as u32) << i));
    MI_SERVICES.store(256 | available | (idevice::rsd::offered_services() << 4), Ordering::Relaxed);
    MI_RETRY.store(false, Ordering::Relaxed);
    MI_STEP.store(0, Ordering::Relaxed);
    if matches!(operation.mode, RemoteMode::ScreenshotProbe) && available != 15 {
        MI_STEP.store(5, Ordering::Relaxed);
        return Err(developer_image_incompatible());
    }''')
p.write_text(s)
