/* Host/ARM research boundary: prepare a bitmap, never write to display or flash. */
#include "../ifc1_bridge.h"
#include <stdint.h>
extern size_t ifc1_arm_workspace_size(void);
extern size_t ifc1_arm_workspace_align(void);
extern int ifc1_arm_render_ws(const uint8_t *,size_t,const face_data *,uint8_t *,uint8_t *,size_t);
typedef struct {uintptr_t first,last;} span;
static int area(span *s,const void *p,size_t n){
 uintptr_t a=(uintptr_t)p;
 if(!a||!n||n>UINTPTR_MAX-a)return 0;
 s->first=a;s->last=a+n;return 1;
}
int arm_research_prepare(const uint8_t *file,size_t n,const face_data *d,
 uint8_t *pixels,size_t pixels_n,uint8_t *gate,size_t gate_n,uint8_t *work,size_t work_n){
 size_t required=ifc1_arm_workspace_size(),alignment=ifc1_arm_workspace_align();
 span s[5];
 if(n<16||n>IFC1_MAX_FILE||pixels_n<IFC1_BYTES||gate_n<IFC1_WORK_BYTES||
    work_n<required||!alignment||((uintptr_t)work%alignment)||
    ((uintptr_t)d%_Alignof(face_data)))return 0;
 if(!area(s,file,n)||!area(s+1,d,sizeof *d)||!area(s+2,pixels,IFC1_BYTES)||
    !area(s+3,gate,IFC1_WORK_BYTES)||!area(s+4,work,required))return 0;
 for(unsigned i=0;i<5;i++)for(unsigned j=i+1;j<5;j++)
  if(s[i].first<s[j].last&&s[j].first<s[i].last)return 0;
 if(!face_valid(d)||!ifc1_preflight_ws(file,n,gate,gate_n))return 0;
 return ifc1_arm_render_ws(file,n,d,pixels,work,work_n);
}
