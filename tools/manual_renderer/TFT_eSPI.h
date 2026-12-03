#pragma once
// Software drawing adapter for manual illustrations, not the embedded TFT driver.
#include "Arduino.h"
#include <fstream>
#include <string>
#include <vector>
#define PROGMEM
#include <Fonts/Font16.c>
#include <Fonts/Font32rle.c>
constexpr uint16_t TFT_WHITE=0xFFFF,TFT_BLACK=0,TFT_RED=0xF800;
class ManualSurface {
public:
 int w=480,h=320,font=1,size=1; uint16_t fg=0,bg=0xFFFF; bool transparent=false;
 std::vector<uint16_t> pixels=std::vector<uint16_t>(480*320,0xFFFF);
 void resize(int W,int H){w=W;h=H;pixels.assign(w*h,0xFFFF);}
 void pixel(int x,int y,uint16_t c){if(x>=0&&x<w&&y>=0&&y<h)pixels[y*w+x]=c;}
 void fillRect(int x,int y,int W,int H,uint16_t c){for(int yy=std::max(y,0);yy<std::min(y+H,h);++yy)for(int xx=std::max(x,0);xx<std::min(x+W,w);++xx)pixel(xx,yy,c);}
 void fillSprite(uint16_t c){std::fill(pixels.begin(),pixels.end(),c);}
 void fillScreen(uint16_t c){fillSprite(c);}
 void drawLine(int x,int y,int X,int Y,uint16_t c){int dx=abs(X-x),sx=x<X?1:-1,dy=-abs(Y-y),sy=y<Y?1:-1,err=dx+dy;for(;;){pixel(x,y,c);if(x==X&&y==Y)break;int e=2*err;if(e>=dy){err+=dy;x+=sx;}if(e<=dx){err+=dx;y+=sy;}}}
 void drawFastHLine(int x,int y,int W,uint16_t c){fillRect(x,y,W,1,c);}
 void drawFastVLine(int x,int y,int H,uint16_t c){fillRect(x,y,1,H,c);}
 void drawCircle(int x,int y,int r,uint16_t c){int a=0,b=r,e=1-r;while(a<=b){for(auto p:std::vector<std::pair<int,int>>{{a,b},{b,a},{-a,b},{-b,a},{a,-b},{b,-a},{-a,-b},{-b,-a}})pixel(x+p.first,y+p.second,c);++a;if(e<0)e+=2*a+1;else{--b;e+=2*(a-b)+1;}}}
 void fillRoundRect(int x,int y,int W,int H,int r,uint16_t c){for(int yy=std::max(y,0);yy<std::min(y+H,h);++yy)for(int xx=std::max(x,0);xx<std::min(x+W,w);++xx){int cx=std::max(x+r,std::min(x+W-r-1,xx)),cy=std::max(y+r,std::min(y+H-r-1,yy));if((xx-cx)*(xx-cx)+(yy-cy)*(yy-cy)<=r*r)pixel(xx,yy,c);}}
 void fillTriangle(int x1,int y1,int x2,int y2,int x3,int y3,uint16_t c){auto edge=[](int ax,int ay,int bx,int by,int x,int y){return (x-ax)*(by-ay)-(y-ay)*(bx-ax);};for(int y=std::max(0,std::min({y1,y2,y3}));y<=std::min(h-1,std::max({y1,y2,y3}));++y)for(int x=std::max(0,std::min({x1,x2,x3}));x<=std::min(w-1,std::max({x1,x2,x3}));++x){int a=edge(x1,y1,x2,y2,x,y),b=edge(x2,y2,x3,y3,x,y),d=edge(x3,y3,x1,y1,x,y);if((a>=0&&b>=0&&d>=0)||(a<=0&&b<=0&&d<=0))pixel(x,y,c);}}
 void setTextFont(int f){font=f;}
 void setTextSize(int s){size=s;}
 void setTextColor(uint16_t c,uint16_t b){fg=c;bg=b;transparent=false;}
 void setTextColor(uint16_t c){fg=c;transparent=true;}
 int fontHeight(){return (font==4?26:16)*size;}
 int charWidth(unsigned char c,int f){return c>=32&&c<128?(f==4?widtbl_f32:widtbl_f16)[c-32]:0;}
 int textWidth(const char*s,int f){int n=0;for(;*s;++s)n+=charWidth(*s,f);return n*size;}
 void drawString(const char*s,int x,int y,int f){for(;*s;++s){unsigned char c=*s;if(c<32||c>=128)continue;int W=charWidth(c,f),H=f==4?26:16;const unsigned char*data=f==4?chrtbl_f32[c-32]:chrtbl_f16[c-32];if(f==4){int at=0;while(at<W*H){unsigned char run=*data++;bool on=run&0x80;int n=(run&0x7F)+1;for(int i=0;i<n&&at<W*H;++i,++at)if(on||!transparent)fillRect(x+(at%W)*size,y+(at/W)*size,size,size,on?fg:bg);}}else{int stride=(W+6)/8;for(int yy=0;yy<H;++yy)for(int xx=0;xx<W;++xx){bool on=(data[yy*stride+xx/8]&(0x80>>(xx%8)));if(on||!transparent)fillRect(x+xx*size,y+yy*size,size,size,on?fg:bg);}}x+=W*size;}}
 void drawCentreString(const char*s,int x,int y,int f){drawString(s,x-textWidth(s,f)/2,y,f);}
 void save(const std::string&path){std::ofstream out(path,std::ios::binary);out<<"P6\n"<<w<<" "<<h<<"\n255\n";for(uint16_t c:pixels){out.put(((c>>11)&31)*255/31);out.put(((c>>5)&63)*255/63);out.put((c&31)*255/31);}}
};
class TFT_eSPI:public ManualSurface {public:void init(){} void setRotation(int){} };
class TFT_eSprite:public ManualSurface {TFT_eSPI*target;public:explicit TFT_eSprite(TFT_eSPI*t):target(t){} void setColorDepth(int){}void*createSprite(int W,int H){resize(W,H);return this;}bool pushSprite(int x,int y,int sx,int sy,int W,int H){for(int yy=0;yy<H;++yy)for(int xx=0;xx<W;++xx)target->pixel(x+xx,y+yy,pixels[(sy+yy)*w+sx+xx]);return true;}};
