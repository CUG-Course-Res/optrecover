#include <stddef.h>

/* Recognize a whole byte string, not a NUL-terminated prefix. */
enum token { OTHER, DIGIT, SIGN, DOT, EXP, NTOKENS };
enum state { START, PREFIX, INTEGER, POINT, FRACTION, POWER, POWER_SIGN,
             EXPONENT, DEAD, NSTATES };

/* Each section has one byte per entry. No implicit string terminator. */
static const unsigned char classify[256]
    __attribute__((section(".rodata.fsm_class"))) = {
    ['0'] = DIGIT, ['1'] = DIGIT, ['2'] = DIGIT, ['3'] = DIGIT,
    ['4'] = DIGIT, ['5'] = DIGIT, ['6'] = DIGIT, ['7'] = DIGIT,
    ['8'] = DIGIT, ['9'] = DIGIT,
    ['-'] = SIGN, ['+'] = SIGN, ['.'] = DOT, ['e'] = EXP, ['E'] = EXP
};

static const unsigned char next[NSTATES][NTOKENS]
    __attribute__((section(".rodata.fsm_edges"))) = {
    /*               OTHER   DIGIT     SIGN        DOT     EXP   */
    [START]      = { DEAD,   INTEGER,  PREFIX,     DEAD,   DEAD  },
    [PREFIX]     = { DEAD,   INTEGER,  DEAD,       DEAD,   DEAD  },
    [INTEGER]    = { DEAD,   INTEGER,  DEAD,       POINT,  POWER },
    [POINT]      = { DEAD,   FRACTION, DEAD,       DEAD,   DEAD  },
    [FRACTION]   = { DEAD,   FRACTION, DEAD,       DEAD,   POWER },
    [POWER]      = { DEAD,   EXPONENT, POWER_SIGN, DEAD,   DEAD  },
    [POWER_SIGN] = { DEAD,   EXPONENT, DEAD,       DEAD,   DEAD  },
    [EXPONENT]   = { DEAD,   EXPONENT, DEAD,       DEAD,   DEAD  },
    [DEAD]       = { DEAD,   DEAD,     DEAD,       DEAD,   DEAD  }
};

static const unsigned char accept[NSTATES]
    __attribute__((section(".rodata.fsm_accept"))) = {
    [INTEGER] = 1, [FRACTION] = 1, [EXPONENT] = 1
};

int decimal_table(const unsigned char *p, size_t len) {
    unsigned s = START;
    for (size_t i = 0; i < len; ++i)
        s = next[s][classify[p[i]]];
    return accept[s];
}

int decimal_switch(const unsigned char *p, size_t len) {
    enum state s = START;
    for (size_t i = 0; i < len; ++i) {
        unsigned t = classify[p[i]];
        switch (s) {
        case START:
            s = t == SIGN ? PREFIX : t == DIGIT ? INTEGER : DEAD;
            break;
        case PREFIX:
            s = t == DIGIT ? INTEGER : DEAD;
            break;
        case INTEGER:
            if (t == DOT) s = POINT;
            else if (t == EXP) s = POWER;
            else if (t != DIGIT) s = DEAD;
            break;
        case POINT:
            s = t == DIGIT ? FRACTION : DEAD;
            break;
        case FRACTION:
            if (t == EXP) s = POWER;
            else if (t != DIGIT) s = DEAD;
            break;
        case POWER:
            s = t == SIGN ? POWER_SIGN : t == DIGIT ? EXPONENT : DEAD;
            break;
        case POWER_SIGN:
        case EXPONENT:
            s = t == DIGIT ? EXPONENT : DEAD;
            break;
        case DEAD:
            break;
        default:
            return 0;
        }
    }
    return s == INTEGER || s == FRACTION || s == EXPONENT;
}
