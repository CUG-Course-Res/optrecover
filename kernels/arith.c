#include <stdint.h>

uint32_t quotient10(uint32_t x) {
    return x / 10u;
}

uint32_t remainder10(uint32_t x) {
    return x % 10u;
}

uint32_t quotient7(uint32_t x) {
    return x / 7u;
}

uint32_t remainder7(uint32_t x) {
    return x % 7u;
}

int32_t signed_quotient10(int32_t x) {
    return x / 10;
}

/* One unit above the multiplier for u32 division by 10. */
uint32_t near10(uint32_t x) {
    return (uint32_t)(((uint64_t)x * UINT64_C(0xccccccce)) >> 35);
}
