#import "SkydiveAudio.h"
#include <stdbool.h>
#include <stdint.h>

// Fixed app choices only, served by the current paired screenshot loop.
uint64_t skydive_launch_begin(uint32_t target);
int32_t skydive_launch_poll(uint64_t request, bool clear);
bool skydive_launch_available(void);
int32_t skydive_launch_ms(uint64_t request, bool service);
uint32_t skydive_readiness_step(void);
bool skydive_readiness_only(void);
bool skydive_readiness_retry(void);
uint32_t skydive_service_flags(void);
uint64_t skydive_capture_metric(uint32_t index);
