#ifndef IFC1_BRIDGE_H
#define IFC1_BRIDGE_H
#include <stddef.h>
#include <stdint.h>
#include "face.h"
#define IFC1_BYTES 2048u
#define IFC1_MAX_FILE 32768u
#define IFC1_WORK_BYTES (IFC1_MAX_FILE/16u+1u)
/* Pure offline boundary. No firmware calls or file writes. Renderer returns 1
 * only on success, writes exactly 2048 bytes of MSB-first packed pixels. */
typedef int (*ifc1_engine)(const uint8_t *,size_t,const face_data *,uint8_t *);
/* Caller-owned nonoverlapping workspace, cleared on each invocation. */
int ifc1_preflight_ws(const uint8_t *,size_t,uint8_t *,size_t);
int ifc1_preview_ws(const uint8_t *,size_t,const face_data *,uint8_t *,ifc1_engine,rect_fn,void *,uint8_t *,size_t);
/* Host convenience wrappers only; allocate workspace on stack. */
int ifc1_preflight(const uint8_t *,size_t);
int ifc1_preview(const uint8_t *,size_t,const face_data *,uint8_t *,ifc1_engine,rect_fn,void *);
int ifc1_rust_render(const uint8_t *,size_t,const face_data *,uint8_t *);
#endif
