import Foundation

// Sample native totals at session boundaries. Retry if a frame finished mid-read.
struct CaptureMetrics {
    private let values: [Int]
    init() {
        var result = [Int]()
        for _ in 0..<3 {
            result = (0..<6).map { Int(clamping:skydive_capture_metric(UInt32($0))) }
            if result[0] == Int(clamping:skydive_capture_metric(0)) { break }
        }
        values = result
    }

    @MainActor func finish(_ diagnostics: GlideDiagnostics) {
        let current = CaptureMetrics()
        let delta = zip(current.values,values).map { max(0,$0 - $1) }
        diagnostics.capture(count:delta[0],bytes:delta[1],totalUS:delta[2],firstUS:delta[3],
                            validationUS:delta[4],retries:delta[5])
    }
}
