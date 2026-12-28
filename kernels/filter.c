#include <stddef.h>
#include <stdint.h>

/* p addresses the centre of an interior pixel. pitch is a row stride in bytes. */
uint8_t box(const uint8_t *p, ptrdiff_t pitch) {
    const uint8_t *u = p - pitch, *v = p + pitch;
    unsigned sum = u[-1] + u[0] + u[1] +
                   p[-1] + p[0] + p[1] +
                   v[-1] + v[0] + v[1];
    return sum / 9;
}

uint8_t tent(const uint8_t *p, ptrdiff_t pitch) {
    const uint8_t *u = p - pitch, *v = p + pitch;
    unsigned sum = u[-1] + 2*u[0] + u[1] +
                 2*p[-1] + 4*p[0] + 2*p[1] +
                   v[-1] + 2*v[0] + v[1];
    return sum / 16;
}
