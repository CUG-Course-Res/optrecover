#include <assert.h>
#include <stdint.h>
#include <stdio.h>

uint32_t quotient10(uint32_t x);
uint32_t remainder10(uint32_t x);
uint32_t quotient7(uint32_t x);
uint32_t remainder7(uint32_t x);
int32_t signed_quotient10(int32_t x);
uint32_t near10(uint32_t x);

/* Test the defining property x = q*d + r, not a second copy of x / d. */
static void check_unsigned(uint32_t x) {
    uint32_t q = quotient10(x), r = remainder10(x);
    assert(r < 10 && (uint64_t)q * 10 + r == x);
    q = quotient7(x);
    r = remainder7(x);
    assert(r < 7 && (uint64_t)q * 7 + r == x);
}

static void check_signed(int32_t x) {
    int64_t r = x - (int64_t)signed_quotient10(x) * 10;
    assert(-10 < r && r < 10);
    assert(x < 0 ? r <= 0 : r >= 0);
}

int main(void) {
    for (int32_t i = 0; i < 65536; ++i) {
        check_unsigned((uint32_t)i);
        check_unsigned(UINT32_MAX - (uint32_t)i);
        check_signed(i);
        check_signed(-i);
        check_signed(INT32_MIN + i);
        check_signed(INT32_MAX - i);
        assert(near10((uint32_t)i) == quotient10((uint32_t)i));
    }
    /* This counterexample is invisible to a small-input regression suite. */
    uint32_t x = UINT32_C(4294967289);
    assert(quotient10(x) == 429496728u);
    assert(near10(x) == 429496729u);
    puts("arith: quotient/remainder and signed boundaries passed; "
         "near10 differs from /10 at 4294967289");
    return 0;
}
