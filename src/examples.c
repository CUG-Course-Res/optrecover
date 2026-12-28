int constants(void) {
    int a = 10, b = 20;
    return a + b;
}

int times10(int x) {
    return x * 10;
}

int unused(int x) {
    int a = x * 10;
    int b = x + 5;
    return b;
}

int maximum(int a, int b) {
    if (a > b)
        return a;
    return b;
}

static int square(int x) {
    return x * x;
}

int plus1(int x) {
    return square(x) + 1;
}

int sum100(void) {
    int sum = 0;
    for (int i = 1; i <= 100; ++i)
        sum += i;
    return sum;
}
