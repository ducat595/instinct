#include "face.h"
/* Original 3x5 glyphs; row bits, MSB at left. */
static const uint8_t glyph[13][5] = {
 {7,5,5,5,7},{2,6,2,2,7},{7,1,7,4,7},{7,1,7,1,7},{5,5,7,1,1},
 {7,4,7,1,7},{7,4,7,5,7},{7,1,2,2,2},{7,5,7,5,7},{7,5,7,1,7},
 {0,2,0,2,0},{1,1,2,4,4},{5,1,2,4,5}
};
int face_valid(const face_data *d) {
 if (!d || d->hour>23 || d->minute>59 || d->year<2000 || d->year>2099 ||
     d->month<1 || d->month>12 || d->day<1 || d->battery>100) return 0;
 static const uint8_t days[12]={31,28,31,30,31,30,31,31,30,31,30,31};
 unsigned max=days[d->month-1]+(d->month==2 && d->year%4==0);
 return d->day<=max;
}
static void digit(rect_fn r,void *c,int x,int y,unsigned n,int scale) {
 for(int row=0;row<5;row++) for(int col=0;col<3;col++)
  if(glyph[n][row]&(4>>col)) r(c,x+col*scale,y+row*scale,scale,scale,1);
}
static void two(rect_fn r,void *c,int x,int y,unsigned n,int s){
 digit(r,c,x,y,n/10,s);digit(r,c,x+4*s,y,n%10,s);
}
int face_render(const face_data *d, rect_fn r, void *c) {
 if(!r || !face_valid(d))return 0;
 /* All drawing is below y=49, leaving the stock round inset untouched. */
 r(c,0,49,128,79,0);
 two(r,c,17,53,d->hour,5);digit(r,c,57,53,10,5);two(r,c,77,53,d->minute,5);
 two(r,c,7,87,d->month,3);digit(r,c,31,87,11,3);two(r,c,43,87,d->day,3);
 unsigned b=d->battery;
 digit(r,c,77,87,b/100,3);digit(r,c,89,87,(b/10)%10,3);digit(r,c,101,87,b%10,3);digit(r,c,113,87,12,3);
 r(c,7,111,114,1,1);r(c,7,121,114,1,1);r(c,7,112,1,9,1);r(c,120,112,1,9,1);
 if(b) r(c,9,114,(int)((110*b)/100),5,1);
 return 1;
}
