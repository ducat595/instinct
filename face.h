#ifndef APAC_FACE_H
#define APAC_FACE_H
#include <stdint.h>
typedef void (*rect_fn)(void *, int, int, int, int, int);
typedef struct { unsigned hour, minute, year, month, day, battery; } face_data;
int face_valid(const face_data *d);
int face_render(const face_data *d, rect_fn rect, void *ctx);
#endif
