#include <stddef.h>
#include <stdint.h>

/* GCC controls for the two non-SIMD variants; no hand-written assembly. */
#define SCALAR_ONLY __attribute__((optimize("no-tree-vectorize", "no-unroll-loops")))

SCALAR_ONLY
uint32_t dot_scalar(const uint32_t *a, const uint32_t *b, size_t n) {
    uint32_t sum = 0;
    for (size_t i = 0; i < n; ++i)
        sum += a[i] * b[i];
    return sum;
}

SCALAR_ONLY
uint32_t dot_unrolled(const uint32_t *a, const uint32_t *b, size_t n) {
    uint32_t s0 = 0, s1 = 0, s2 = 0, s3 = 0;
    const size_t end = n - n % 4;
    size_t i = 0;
    for (; i < end; i += 4) {
        s0 += a[i]     * b[i];
        s1 += a[i + 1] * b[i + 1];
        s2 += a[i + 2] * b[i + 2];
        s3 += a[i + 3] * b[i + 3];
    }
    uint32_t sum = s0 + s1 + s2 + s3;
    for (; i < n; ++i)
        sum += a[i] * b[i];
    return sum;
}

uint32_t dot_auto(const uint32_t *a, const uint32_t *b, size_t n) {
    uint32_t sum = 0;
    for (size_t i = 0; i < n; ++i)
        sum += a[i] * b[i];
    return sum;
}
