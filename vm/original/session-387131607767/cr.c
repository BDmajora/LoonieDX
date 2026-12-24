#include <windows.h>
static volatile int depth;
static int __attribute__((noinline)) deep(int n){volatile char b[4000];b[0]=n;depth++;return deep(n+1)+b[0];}
static BOOL CALLBACK cb(HWND w,LPARAM l){if(l==1)deep(0);if(l==2){__asm__ volatile("int $0x29"::"c"(5));}*(volatile int*)0x10=1;return 1;}
int main(int c,char**v){SetErrorMode(3);EnumWindows(cb,c-1);return 0;}
