"""Apply local image transport changes to disposable, verified source copies."""
from pathlib import Path
import shutil

scripts = Path(__file__).resolve().parent
rust = Path('Rust/DeviceHubFFI/src')
vendor = Path('Vendor/idevice/idevice/src')


def edit(file, pairs):
    text = file.read_text()
    for before, after in pairs:
        assert text.count(before) == 1, (file, before)
        text = text.replace(before, after)
    file.write_text(text)

# Measure until the first XPC reply data chunk, independently for each client.
edit(vendor/'xpc/mod.rs', [
('    root_id: u64,', '''    root_id: u64,
    pub(crate) first_chunk: Option<std::time::Instant>,'''),
('            root_id: 1,','            root_id: 1,\n            first_chunk: None,'),
('        self.recv_from_channel(REPLY_CHANNEL).await', '''        self.first_chunk = None;
        self.recv_from_channel(REPLY_CHANNEL).await'''),
('                    let chunk = self.h2_client.read(channel).await?;', '''                    let chunk = self.h2_client.read(channel).await?;
                    if channel == REPLY_CHANNEL && !chunk.is_empty() && self.first_chunk.is_none() {
                        self.first_chunk = Some(std::time::Instant::now());
                    }''')])
edit(vendor/'services/core_device/screencaptureservices.rs', [
('    /// Capture a screenshot', '''    pub fn first_chunk(&self) -> Option<std::time::Instant> { self.inner.inner.first_chunk }

    /// Capture a screenshot'''),
('        let res = self', '        let mut res = self'),
('res.as_dictionary().and_then(|d| d.get("image"))','res.as_dictionary_mut().and_then(|d| d.remove("image"))'),
('Ok(image.clone())','Ok(image)')])
shutil.copyfile(scripts/'mi-capture.rs',rust/'mi_capture.rs')
edit(rust/'protocol.rs', [
('async fn read_probe_frame(', '''#[path="mi_capture.rs"]
mod mi_capture;
async fn read_probe_frame('''),
('    let screenshot = stage(', '''    let start = std::time::Instant::now();
    let screenshot = stage('''),
('    let dimensions = validate_png(&screenshot).map_err(|_| {', '''    let total = start.elapsed().as_micros() as u64;
    let first = screenshot_client.first_chunk().map_or(total, |t| t.saturating_duration_since(start).as_micros() as u64);
    let checking = std::time::Instant::now();
    let dimensions = validate_png(&screenshot).map_err(|_| {'''),
('    emitter.screenshot(screenshot, dimensions)?;', '''    mi_capture::record(screenshot.len(), total, first, checking.elapsed().as_micros() as u64);
    emitter.screenshot(screenshot, dimensions)?;'''),
('            let dimensions = match read_probe_frame(&mut screen, emitter).await {','''            let frame_start = tokio::time::Instant::now();
            let dimensions = match read_probe_frame(&mut screen, emitter).await {'''),
('                    screen = open_screenshot_service(readiness, adapter, handshake).await?;', '''                    mi_capture::retry();
                    screen = open_screenshot_service(readiness, adapter, handshake).await?;'''),
('            tokio::time::sleep(Duration::from_millis(65)).await;', '''            // Cap at 10 Hz. Slow requests already consume the interval.
            tokio::time::sleep_until(frame_start + Duration::from_millis(100)).await;''')])
