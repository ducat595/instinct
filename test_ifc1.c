#include "ifc1_bridge.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static unsigned calls, engine_calls, fail;
static uint8_t screen[128*128];
static int mock(const uint8_t *p,size_t n,const face_data *d,uint8_t *px){
 assert(p&&n&&d);engine_calls++;memset(px,255,IFC1_BYTES);return !fail;
}
static void draw(void *ctx,int x,int y,int w,int h,int ink){
 (void)ctx;assert(x>=0&&y>=49&&w>0&&h>0&&x+w<=128&&y+h<=128);calls++;
 for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++)screen[j*128+i]=(uint8_t)ink;
}
int main(void){
 /* Independent format-conforming fixture: IFC1 v1, one RECT op, no assets. */
 uint8_t file[]={73,70,67,49,1,0,16,0,12,0,0,0,28,0,0,0,1,12,0,0,49,0,128,0,79,0,1,0};
 uint8_t px[IFC1_BYTES];face_data d={23,41,2026,12,27,78};
 assert(ifc1_preflight(file,sizeof file));
 for(size_t n=0;n<sizeof file;n++)assert(!ifc1_preflight(file,n));
 puts("PASS valid RECT fixture and all 28 truncations");
 uint8_t work[IFC1_WORK_BYTES+2];memset(work,0xff,sizeof work);
 assert(!ifc1_preflight_ws(file,sizeof file,0,IFC1_WORK_BYTES));
 assert(!ifc1_preflight_ws(file,sizeof file,work+1,IFC1_WORK_BYTES-1));
 for(size_t i=0;i<sizeof work;i++)assert(work[i]==255);
 assert(ifc1_preflight_ws(file,sizeof file,work+1,IFC1_WORK_BYTES));
 assert(work[0]==255&&work[sizeof work-1]==255);
 memset(work+1,0xff,IFC1_WORK_BYTES);
 assert(ifc1_preflight_ws(file,sizeof file,work+1,IFC1_WORK_BYTES));
 assert(work[0]==255&&work[sizeof work-1]==255);
 assert(!ifc1_preview_ws(file,sizeof file,&d,px,mock,draw,0,work+1,0));
 assert(!engine_calls&&!calls);
 puts("PASS caller workspace: null, short, dirty, reused, canaries, no callback on failure");
 const unsigned off[]={0,4,6,8,12,16,17};
 for(unsigned i=0;i<sizeof off/sizeof off[0];i++){unsigned a=off[i];uint8_t save=file[a];file[a]=255;assert(!ifc1_preflight(file,sizeof file));file[a]=save;}
 puts("PASS seven malformed header/op cases");
 memset(screen,9,sizeof screen);
 assert(ifc1_preview_ws(file,sizeof file,&d,px,mock,draw,0,work+1,IFC1_WORK_BYTES));assert(calls==80&&engine_calls==1);
 for(unsigned i=0;i<sizeof screen;i++)assert(screen[i]==(i<49*128?9:1));
 puts("PASS engine callback and lower-region-only output (10,112 pixels; top 6,272 unchanged)");
 calls=engine_calls=0;fail=1;
 assert(!ifc1_preview(file,sizeof file,&d,px,mock,draw,0)&&calls==0&&engine_calls==1);
 puts("PASS engine failure leaves stock preview unchanged");
 engine_calls=0;d.minute=60;assert(!ifc1_preview(file,sizeof file,&d,px,mock,draw,0)&&!calls&&!engine_calls);
 d.minute=41;file[0]=0;assert(!ifc1_preview(file,sizeof file,&d,px,mock,draw,0)&&!calls&&!engine_calls);
 puts("PASS invalid live data and invalid file never reach engine");
 /* Random malformed inputs exercise bounds under sanitizers. */
 uint8_t b[512];uint32_t seed=42;unsigned accepted=0;
 for(unsigned i=0;i<100000;i++){seed=seed*1664525u+1013904223u;size_t n=seed%sizeof b;for(size_t j=0;j<n;j++){seed=seed*1664525u+1013904223u;b[j]=(uint8_t)(seed>>24);}accepted+=ifc1_preflight(b,n)!=0;}
 assert(accepted==0);puts("PASS 100,000 random byte inputs (all rejected)");
 return 0;
}
