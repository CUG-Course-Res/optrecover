#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

uint8_t box(const uint8_t *, ptrdiff_t);
uint8_t tent(const uint8_t *, ptrdiff_t);

/* Record the input neighbourhood and both compiled outputs for replay. */
static int check(const uint8_t *p, int pitch, FILE *out) {
    unsigned sum = 0, weighted = 0;
    uint8_t row[11];
    int k = 0;
    for (int y = -1; y <= 1; ++y)
        for (int x = -1; x <= 1; ++x) {
            unsigned v = p[y * pitch + x];
            row[k++] = v;
            sum += v;
            weighted += v * (y ? 1 : 2) * (x ? 1 : 2);
        }
    row[9] = box(p, pitch);
    row[10] = tent(p, pitch);
    return row[9] == sum / 9 && row[10] == weighted / 16 &&
           fwrite(row, sizeof row, 1, out) == 1;
}

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    FILE *out = fopen(argv[1], "wb");
    if (!out) return 1;
    enum { W = 37, H = 23, PAD = 11 };
    uint8_t image[(W + PAD) * H];
    size_t n = 0;
    for (int pitch = W; pitch <= W + PAD; pitch += PAD) {
        for (int pattern = 0; pattern < 4; ++pattern) {
            memset(image, 0xab, sizeof image);
            for (int y = 0; y < H; ++y)
                for (int x = 0; x < W; ++x) {
                    uint8_t pixels[] = {0, 255, (x == 17 && y == 9) ? 255 : 0,
                                        (uint8_t)(y * 39 + x * x + x * y)};
                    image[y*pitch + x] = pixels[pattern];
                }
            for (int y = 1; y < H-1; ++y)
                for (int x = 1; x < W-1; ++x) {
                    if (!check(image + y*pitch + x, pitch, out)) return 1;
                    ++n;
                }
        }
    }
    if (fclose(out)) return 1;
    printf("filter: %zu interior pixels, two kernels, two row pitches passed\n", n);
    return 0;
}
