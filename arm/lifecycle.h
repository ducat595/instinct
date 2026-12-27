#ifndef APAC_LIFECYCLE_H
#define APAC_LIFECYCLE_H
#include "../ifc1_bridge.h"
/* Platform callbacks are an explicit trust boundary: no device backend is approved.
 * load: 1 exact snapshot, 0 absent, -1 error, rejects oversize/trailing data.
 * state_read: 1 exact 10 bytes, 0 absent, -1 unreadable or malformed size.
 * state_commit: 1 only after durable persistence; close/readback alone not proof.
 * disabled: 0 enabled, 1 OFF, -1 IO error. present: 1 success, 0 stock repaint needed.
 * All callbacks must be synchronous, serial, and respect provided capacities. */
typedef struct {
 void *ctx;
 int (*disabled)(void *);
 int (*load)(void *,uint8_t *,size_t,size_t *);
 int (*state_read)(void *,uint8_t *);
 int (*state_commit)(void *,const uint8_t *);
 int (*present)(void *,const uint8_t *);
} apac_ops;
enum { APAC_STOCK=0, APAC_DRAWN=1, APAC_REPAINT=-1 };
/* Stock renderer has already run. No output to screen before verified bitmap.
 * This is a first-activation guard, not a watchdog or boot-loop guarantee. */
int apac_face_cycle(const apac_ops *,const face_data *,uint8_t *,size_t,
 uint8_t *,size_t,uint8_t *,size_t,uint8_t *,size_t);
typedef void (*apac_rect)(void *,int,int,int,int,int);
void apac_blit_stock_inset(const uint8_t *,apac_rect,void *);
#endif
