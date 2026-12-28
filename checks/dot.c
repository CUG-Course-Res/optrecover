#include <inttypes.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

typedef uint32_t Dot(const uint32_t *, const uint32_t *, size_t);
extern Dot dot_scalar, dot_unrolled, dot_auto;

/* Wider intermediate values and reverse traversal, independent of the kernels. */
static uint32_t reference(const uint32_t *a, const uint32_t *b, size_t n) {
    uint64_t sum = 0;
    while (n) {
        --n;
        sum += (uint64_t)a[n] * b[n];
    }
    return (uint32_t)sum;
}

static int check(const uint32_t *a, const uint32_t *b, size_t n) {
    const uint32_t expected = reference(a, b, n);
    Dot *const implementations[] = {dot_scalar, dot_unrolled, dot_auto};
    const char *names[] = {"dot_scalar", "dot_unrolled", "dot_auto"};
    for (size_t k = 0; k < 3; ++k) {
        const uint32_t actual = implementations[k](a, b, n);
        if (actual != expected) {
            fprintf(stderr, "%s: n=%zu, got %" PRIu32 ", expected %" PRIu32 "\n",
                    names[k], n, actual, expected);
            return 0;
        }
    }
    return 1;
}

int main(void) {
    enum { LIMIT = 257 };
    _Alignas(16) uint32_t a[LIMIT + 1], b[LIMIT + 2];
    size_t cases = 0;
    for (size_t i = 0; i < LIMIT + 2; ++i) {
        if (i < LIMIT + 1)
            a[i] = UINT32_MAX - (uint32_t)i * UINT32_C(0x9e3779b9);
        b[i] = (uint32_t)i * UINT32_C(0x6c8e9cf5) + 7u;
    }
    for (size_t n = 0; n <= LIMIT; ++n) {
        if (!check(a, b, n) || !check(a + 1, b + 2, n) || !check(a, a, n))
            return 1;
        cases += 3;
    }
    /* Only one nonzero weight: verify the contribution of every position. */
    for (size_t i = 0; i < 11; ++i)
        b[i] = 0;
    for (size_t i = 0; i < 11; ++i) {
        b[i] = 1;
        if (!check(a, b, 11))
            return 1;
        b[i] = 0;
        ++cases;
    }
    printf("dot: %zu input cases passed for each of 3 implementations\n", cases);
    return 0;
}
