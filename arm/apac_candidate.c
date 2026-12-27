/* Exact-model static ABI candidate. Compiled to a relocatable object ONLY.
 * No hook, no startup entry, no GCD. Do not execute: runtime ABI unverified.
 * No write adapter: persistent marker durability is not established. */
#include "lifecycle.h"
#define APAC_RESEARCH_ONLY 1
#define FN(T,A) ((T)((uintptr_t)(A)|1u))
typedef int (*now_fn)(uint32_t *);
typedef void (*convert_fn)(void *,const void *,unsigned,unsigned);
typedef unsigned char (*battery_fn)(unsigned);
typedef uintptr_t (*dc_fn)(void);
typedef void (*rect_fn_fw)(uintptr_t,int,int,int,int);
typedef int (*exists_fn)(const uint8_t *);
typedef int (*open_fn)(const uint8_t *,unsigned);
typedef int (*read_fn)(int,void *,unsigned);
typedef int (*close_fn)(int);
static const uint8_t active[]="0:/GARMIN/FACES/ACTIVE.FACE";
static const uint8_t off[]="0:/GARMIN/FACES/OFF";
static const uint8_t state[]="0:/GARMIN/FACES/STATE.BIN";
static unsigned word16(const uint8_t *p){return p[0]|((unsigned)p[1]<<8);}
static uint32_t word32(const uint8_t *p){return word16(p)|((uint32_t)word16(p+2)<<16);}
int apac_candidate_collect(face_data *d){
 if(!d)return 0;
 uint32_t t[2]={0,0};uint8_t hms[8]={0},dt[8]={0};
 if(FN(now_fn,0x10188d88)(t)!=1)return 0;
 convert_fn conv=FN(convert_fn,0x101886ec);
 conv(t,t,*(volatile const uint8_t *)0x2000245f,1);
 conv(hms,t,0x29,1);conv(dt,t,0x2b,1);
 d->hour=word16(hms);d->minute=hms[2];
 d->year=word16(dt+2);d->month=dt[0];d->day=dt[1];
 d->battery=FN(battery_fn,0x195b0)(0);
 return hms[3]<60&&face_valid(d);
}
static int exists(const uint8_t *p){return FN(exists_fn,0x96c04)(p);}
static int exact(int fd,uint8_t *p,size_t n){
 while(n){int k=FN(read_fn,0x971e0)(fd,p,(unsigned)n);
  if(k<=0||(size_t)k>n)return 0;
  p+=k;n-=(size_t)k;}
 return 1;
}
int apac_candidate_load(void *ctx,uint8_t *file,size_t cap,size_t *out){
 (void)ctx;if(!file||!out||cap<16||cap>32768)return -1;
 if(exists(active)!=1)return -1;
 int fd=FN(open_fn,0x96f28)(active,0x20);
 if(fd<0)return -1;
 int ok=exact(fd,file,16);uint32_t n=ok?word32(file+12):0;uint8_t extra;
 ok=ok&&n>=16&&n<=cap&&exact(fd,file+16,n-16)&&FN(read_fn,0x971e0)(fd,&extra,1)==0;
 FN(close_fn,0x96ae0)(fd);if(!ok)return -1;*out=n;return 1;
}
int apac_candidate_off(void *ctx){(void)ctx;return exists(off)!=0;}
int apac_candidate_read_state(void *ctx,uint8_t *dst){
 (void)ctx;if(!dst)return -1;
 /* Absence vs I/O error semantics are NOT verified. Treat all absence as
  * error in this candidate rather than accidentally retry a crashed face. */
 if(exists(state)!=1)return -1;
 int fd=FN(open_fn,0x96f28)(state,0x20);if(fd<0)return -1;
 uint8_t extra;int ok=exact(fd,dst,10)&&FN(read_fn,0x971e0)(fd,&extra,1)==0;
 FN(close_fn,0x96ae0)(fd);return ok?1:-1;
}
/* This is deliberately NOT a functioning device write callback. */
int apac_candidate_commit_unapproved(void *ctx,const uint8_t *p){(void)ctx;(void)p;return 0;}
typedef struct{uintptr_t dc;uint8_t ink,paper;} Gfx;
static void rect(void *ctx,int x,int y,int w,int h,int ink){
 Gfx *g=ctx;volatile uint8_t *p=(volatile uint8_t *)g->dc;
 p[0x31]=p[0x32]=ink?g->ink:g->paper;
 FN(rect_fn_fw,0x101ba96c)(g->dc,x,y,w,h);
}
int apac_candidate_present(void *ctx,const uint8_t *px){
 (void)ctx;if(!px)return 0;
 uintptr_t dc=FN(dc_fn,0x49818)();if(!dc)return 0;
 const volatile uint8_t *theme=*(const volatile uint8_t * const volatile *)0x3cf78;
 if(!theme)return 0;
 Gfx g={dc,theme[4],theme[3]};if(g.ink>1||g.paper>1||g.ink==g.paper)return 0;
 volatile uint8_t *p=(volatile uint8_t *)dc;uint8_t a=p[0x31],b=p[0x32];
 apac_blit_stock_inset(px,rect,&g);p[0x31]=a;p[0x32]=b;return 1;
}
