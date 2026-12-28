#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int decimal_table(const unsigned char *, size_t);
int decimal_switch(const unsigned char *, size_t);

/* Independent specification: consume a sequence of grammar productions. */
static size_t digits(const unsigned char *p, size_t n, size_t i) {
    while (i < n && p[i] >= '0' && p[i] <= '9') ++i;
    return i;
}

static int reference(const unsigned char *p, size_t n) {
    size_t i = 0, end;
    if (i < n && (p[i] == '+' || p[i] == '-')) ++i;
    end = digits(p, n, i);
    if (end == i) return 0;
    i = end;
    if (i < n && p[i] == '.') {
        ++i;
        end = digits(p, n, i);
        if (end == i) return 0;
        i = end;
    }
    if (i < n && (p[i] == 'e' || p[i] == 'E')) {
        ++i;
        if (i < n && (p[i] == '+' || p[i] == '-')) ++i;
        end = digits(p, n, i);
        if (end == i) return 0;
        i = end;
    }
    return i == n;
}

static unsigned count;

static void check(const unsigned char *p, size_t n) {
    int a = decimal_table(p, n), b = decimal_switch(p, n), want = reference(p, n);
    if (a != want || b != want) {
        fprintf(stderr, "FSM mismatch: table=%d switch=%d reference=%d bytes:", a, b, want);
        for (size_t i = 0; i < n; ++i) fprintf(stderr, " %02x", (unsigned)p[i]);
        fputc('\n', stderr);
        exit(EXIT_FAILURE);
    }
    ++count;
}

static void enumerate(unsigned char *p, size_t n) {
    static const unsigned char alphabet[] = { '0', '+', '.', 'e', '?' };
    check(p, n);
    if (n == 7) return;
    for (size_t k = 0; k < sizeof alphabet; ++k) {
        p[n] = alphabet[k];
        enumerate(p, n + 1);
    }
}

int main(void) {
    unsigned char input[32] = { 0 };
    enumerate(input, 0);
    /* Exercise all byte values, including NUL, following each state witness. */
    const char *prefixes[] = { "", "-", "2", "2.", "2.9", "2E", "2E-", "2E7", "?" };
    for (size_t i = 0; i < sizeof prefixes / sizeof *prefixes; ++i) {
        size_t n = strlen(prefixes[i]);
        memcpy(input, prefixes[i], n);
        for (unsigned x = 0; x < 256; ++x) {
            input[n] = (unsigned char)x;
            check(input, n + 1);
            input[n + 1] = '9';
            check(input, n + 2);
        }
    }
    printf("FSM: %u cases passed (table and switch vs independent grammar)\n", count);
    return 0;
}
