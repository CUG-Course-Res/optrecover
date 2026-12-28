#include <assert.h>
#include <stdio.h>

int constants(void);
int times10(int);
int unused(int);
int maximum(int, int);
int plus1(int);
int sum100(void);

int main(void) {
    assert(constants() == 30);
    assert(sum100() == 5050);
    for (int x = -100; x <= 100; ++x) {
        assert(times10(x) == 10 * x);
        assert(unused(x) == x + 5);
        assert(plus1(x) == x * x + 1);
        for (int y = -100; y <= 100; ++y)
            assert(maximum(x, y) == (x >= y ? x : y));
    }
    puts("all six examples passed");
    return 0;
}
