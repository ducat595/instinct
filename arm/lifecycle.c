#include "lifecycle.h"
extern int arm_research_prepare(const uint8_t *,size_t,const face_data *,uint8_t *,size_t,uint8_t *,size_t,uint8_t *,size_t);
static void le32(uint8_t *p,uint32_t v){for(unsigned i=0;i<4;i++)p[i]=(uint8_t)(v>>(8*i));}
static uint32_t fnv(const uint8_t *p,size_t n){
 uint32_t h=UINT32_C(2166136261);
 for(size_t i=0;i<n;i++)h=(h^p[i])*UINT32_C(16777619);
 return h;
}
static int same(const uint8_t *a,const uint8_t *b,unsigned n){
 for(unsigned i=0;i<n;i++)if(a[i]!=b[i])return 0;
 return 1;
}
static int persist(const apac_ops *o,uint8_t *s,uint8_t status){
 uint8_t got[10];s[0]=status;
 return o->state_commit(o->ctx,s)==1 && o->state_read(o->ctx,got)==1 && same(s,got,10);
}
int apac_face_cycle(const apac_ops *o,const face_data *d,uint8_t *file,size_t cap,
 uint8_t *px,size_t pn,uint8_t *gate,size_t gn,uint8_t *work,size_t wn){
 if(!o||!o->disabled||!o->load||!o->state_read||!o->state_commit||!o->present||
    !file||cap<16||cap>IFC1_MAX_FILE||!px||!gate||!work||!face_valid(d))return APAC_STOCK;
 if(o->disabled(o->ctx)!=0)return APAC_STOCK;
 size_t n=0;
 if(o->load(o->ctx,file,cap,&n)!=1||n<16||n>cap)return APAC_STOCK;
 if(!ifc1_preflight_ws(file,n,gate,gn))return APAC_STOCK;
 uint8_t old[10],mark[10]={0};le32(mark+1,(uint32_t)n);le32(mark+5,fnv(file,n));
 int read=o->state_read(o->ctx,old);
 if(read!=0&&read!=1)return APAC_STOCK;
 int known=read==1&&same(old+1,mark+1,8);
 if(known&&old[0]!='G')return APAC_STOCK; /* R/X/unknown: quarantine */
 if(!known&&!persist(o,mark,'R'))return APAC_STOCK;
 if(!arm_research_prepare(file,n,d,px,pn,gate,gn,work,wn)){
  if(!known)(void)persist(o,mark,'X');
  return APAC_STOCK;
 }
 if(o->present(o->ctx,px)!=1){
  (void)persist(o,mark,'X');return APAC_REPAINT;
 }
 if(!known&&!persist(o,mark,'G'))return APAC_REPAINT;
 return APAC_DRAWN;
}
/* WW geometry candidate only: protect the entire stock inset circle. Never
 * enable own_inset until APAC inset ABI and screen geometry are verified. */
static int protected_pixel(int x,int y){
 int dx=2*x+1-210,dy=2*y+1-44;
 return dx*dx+dy*dy<=54*54;
}
void apac_blit_stock_inset(const uint8_t *px,apac_rect rect,void *ctx){
 if(!px||!rect)return;
 for(int y=0;y<128;y++)for(int x=0;x<128;){
  if(protected_pixel(x,y)){x++;continue;}
  int start=x,ink=(px[y*16+x/8]>>(7-x%8))&1;
  do{x++;}while(x<128&&!protected_pixel(x,y)&&((px[y*16+x/8]>>(7-x%8))&1)==ink);
  rect(ctx,start,y,x-start,1,ink);
 }
}
