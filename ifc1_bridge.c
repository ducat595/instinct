#include "ifc1_bridge.h"
static unsigned u16(const uint8_t *p){return (unsigned)p[0]|((unsigned)p[1]<<8);}
static uint32_t u32(const uint8_t *p){return (uint32_t)u16(p)|((uint32_t)u16(p+2)<<16);}
/* Conservative v1 subset: only resources wholly in the data section. */
static int range(size_t off,size_t len,size_t base,size_t n){return off>=base&&off<=n&&len<=n-off;}
static int bitmap(size_t off,unsigned w,unsigned h,size_t base,size_t n){
 if(w>256||h>256)return 0; /* deliberately bounded research policy */
 return range(off,((w+7u)/8u)*h,base,n);
}
static int string_end(const uint8_t *p,size_t off,size_t base,size_t n,size_t *next){
 if(!range(off,1,base,n))return 0;
 for(size_t i=0;i<=160&&i<n-off;i++){
  unsigned c=p[off+i];
  if(!c){*next=off+i+1;return 1;}
  if(c>127)return 0; /* upstream font builder uses ASCII keys */
 }
 return 0;
}
static int literal(const uint8_t *p,size_t off,unsigned fmt,size_t base,size_t n){
 size_t next;return off?string_end(p,off,base,n,&next):fmt!=5;
}
static int font(const uint8_t *p,size_t off,size_t base,size_t n){
 if(!range(off,4,base,n))return 0;
 unsigned h=p[off],cnt=p[off+2];
 if(h==0||!range(off,4u+8u*cnt,base,n))return 0;
 unsigned seen[8]={0};
 for(unsigned i=0;i<cnt;i++){
  const uint8_t *g=p+off+4+8*i; unsigned c=g[0];
  if(seen[c/32]&(UINT32_C(1)<<(c%32)))return 0;
  seen[c/32]|=UINT32_C(1)<<(c%32);
  if(!bitmap(u32(g+4),g[1],h,base,n))return 0;
 }
 return 1;
}
/* All v1 record sizes are even. The caller-owned 2049-byte bitset marks
 * requested forward branch destinations; only actual opcode starts clear bits. */
static void mark(uint8_t *bits,size_t pos){bits[pos/16]|=(uint8_t)(1u<<((pos/2)%8));}
static void clear(uint8_t *bits,size_t pos){bits[pos/16]&=(uint8_t)~(1u<<((pos/2)%8));}
int ifc1_preflight_ws(const uint8_t *p,size_t n,uint8_t *targets,size_t capacity){
 if(!targets||capacity<IFC1_WORK_BYTES)return 0;
 if(!p||n<16||n>IFC1_MAX_FILE||p[0]!='I'||p[1]!='F'||p[2]!='C'||p[3]!='1'||u16(p+4)!=1||u16(p+6)!=16||u32(p+12)!=n)return 0;
 uint32_t len=u32(p+8); if(len>n-16||len==0||len%4)return 0;
 size_t end=16+len,pos=16; unsigned count=0;
 for(size_t i=0;i<IFC1_WORK_BYTES;i++)targets[i]=0;
 static const uint8_t sizes[13]={0,12,16,20,14,20,18,8,8,10,0,14,6};
 while(pos<end){
  clear(targets,pos);
  unsigned code=p[pos];
  if(!code){if(end-pos>3)return 0;while(pos<end)if(p[pos++])return 0;break;}
  if(++count>4096||code>12||end-pos<2)return 0;
  unsigned size=p[pos+1]; if(size<2||size>end-pos)return 0;
  const uint8_t *b=p+pos+2;
  if(code==10){
   if(size<22||b[14]==0||b[14]>59||size!=18u+4u*b[14])return 0;
  }else if(size!=sizes[code])return 0;
  switch(code){
  case 1: if(b[8]>2||b[9]>10)return 0;break;
  case 2: if(b[8]>3||!bitmap(u32(b+10),u16(b+4),u16(b+6),end,n))return 0;break;
  case 3: if(b[4]>2||b[6]>9||b[8]>2||!font(p,u32(b+10),end,n)||!literal(p,u32(b+14),b[6],end,n))return 0;break;
  case 4: if(b[4]>2||b[5]>2)return 0;break;
  case 5: if(b[13]>2)return 0;break;
  case 6: if(b[9]>3||b[14]>2||b[15]>10)return 0;break;
  case 7: {
   size_t next=pos+size,skip=u16(b+4);
   if(b[1]>5||(skip&1)||skip>end-next)return 0;
   mark(targets,next+skip);break;
  }
  case 8: {
   size_t off=u32(b+2); if(b[0]>2||!range(off,0,end,n))return 0;
   for(unsigned i=0;i<b[1];i++)if(!string_end(p,off,end,n,&off))return 0;
   break;
  }
  case 9: if(b[1]>9||!literal(p,u32(b+4),b[1],end,n))return 0;break;
  case 10:
   if(b[8]>3||b[15]>1)return 0;
   for(unsigned i=0;i<b[14];i++)if(!bitmap(u32(b+16+4*i),u16(b+4),u16(b+6),end,n))return 0;
   break;
  case 11: if(b[5]>2)return 0;break;
  default: break;
  }
  pos+=size;
 }
 clear(targets,end);
 for(size_t i=0;i<IFC1_WORK_BYTES;i++)if(targets[i])return 0;
 return count>0;
}
int ifc1_preview_ws(const uint8_t *p,size_t n,const face_data *d,uint8_t *px,ifc1_engine engine,rect_fn draw,void *ctx,uint8_t *work,size_t capacity){
 if(!ifc1_preflight_ws(p,n,work,capacity)||!face_valid(d)||!px||!engine||!draw)return 0;
 for(size_t i=0;i<IFC1_BYTES;i++)px[i]=0;
 if(engine(p,n,d,px)!=1)return 0;
 draw(ctx,0,49,128,79,0);
 for(int y=49;y<128;y++)for(int x=0;x<128;){
  if(!(px[y*16+x/8]&(128u>>(x%8)))){x++;continue;}
  int start=x++;while(x<128&&(px[y*16+x/8]&(128u>>(x%8))))x++;
  draw(ctx,start,y,x-start,1,1);
 }
 return 1;
}

#ifndef IFC1_NO_STACK_WRAPPERS
int ifc1_preflight(const uint8_t *p,size_t n){
 uint8_t work[IFC1_WORK_BYTES];return ifc1_preflight_ws(p,n,work,sizeof work);
}
int ifc1_preview(const uint8_t *p,size_t n,const face_data *d,uint8_t *px,ifc1_engine engine,rect_fn draw,void *ctx){
 uint8_t work[IFC1_WORK_BYTES];return ifc1_preview_ws(p,n,d,px,engine,draw,ctx,work,sizeof work);
}
#endif
