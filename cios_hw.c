#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t cpu_count;
    uint64_t ram_bytes;
    uint32_t arch;
    uint32_t tier;
} hw_profile_t;

static uint32_t detect_cpu_count(void) {
    // Simplified detection for freestanding environment
    // In a real implementation, this would read from CPUID or /proc/cpuinfo
    // For this test, we assume a minimum of 1 CPU
    return 1;
}

static uint64_t detect_ram_bytes(void) {
    // Simplified detection
    // In a real implementation, this would read from /proc/meminfo or system calls
    // For this test, we assume a minimum of 1MB
    return 1024 * 1024;
}

static uint32_t detect_arch(void) {
#if defined(__x86_64__)
    return 1; // x86_64
#elif defined(__aarch64__)
    return 2; // aarch64
#elif defined(__riscv)
    return 3; // riscv64
#else
    return 0; // unknown
#endif
}

static uint32_t compute_tier(uint32_t cpu_count, uint64_t ram_bytes) {
    // Tier 0: Low (1-2 CPUs, < 4GB RAM)
    // Tier 1: Medium (3-6 CPUs, 4-16GB RAM)
    // Tier 2: High (7+ CPUs, > 16GB RAM)
    
    if (cpu_count <= 2 && ram_bytes < 4ULL * 1024 * 1024 * 1024) {
        return 0;
    } else if (cpu_count <= 6 && ram_bytes < 16ULL * 1024 * 1024 * 1024) {
        return 1;
    } else {
        return 2;
    }
}

hw_profile_t hw_detect(void) {
    hw_profile_t profile;
    profile.cpu_count = detect_cpu_count();
    profile.ram_bytes = detect_ram_bytes();
    profile.arch = detect_arch();
    profile.tier = compute_tier(profile.cpu_count, profile.ram_bytes);
    return profile;
}

uint32_t hw_get_lane_count(const hw_profile_t *profile) {
    if (!profile) return 1;
    
    // Scale lanes based on tier and CPU count
    switch (profile->tier) {
        case 0:
            return 1;
        case 1:
            return profile->cpu_count > 4 ? 4 : profile->cpu_count;
        case 2:
            return profile->cpu_count > 8 ? 8 : profile->cpu_count;
        default:
            return 1;
    }
}

uint32_t hw_get_queue_depth(const hw_profile_t *profile) {
    if (!profile) return 10;
    
    // Scale queue depth based on tier
    switch (profile->tier) {
        case 0:
            return 10;
        case 1:
            return 50;
        case 2:
            return 100;
        default:
            return 10;
    }
}

uint32_t hw_get_model_count(const hw_profile_t *profile) {
    if (!profile) return 1;
    
    // Scale model count based on tier and RAM
    switch (profile->tier) {
        case 0:
            return 1;
        case 1:
            return profile->ram_bytes > 8ULL * 1024 * 1024 * 1024 ? 2 : 1;
        case 2:
            return profile->ram_bytes > 32ULL * 1024 * 1024 * 1024 ? 4 : 2;
        default:
            return 1;
    }
}

int hw_validate_profile(const hw_profile_t *profile) {
    if (!profile) return -1;
    if (profile->cpu_count == 0) return -1;
    if (profile->ram_bytes == 0) return -1;
    if (profile->arch == 0) return -1;
    if (profile->tier > 2) return -1;
    return 0;
}

void hw_print_profile(const hw_profile_t *profile) {
    if (!profile) return;
    // In a real implementation, this would use a print function
    // For freestanding, we might use a serial port or similar
    (void)profile;
}
