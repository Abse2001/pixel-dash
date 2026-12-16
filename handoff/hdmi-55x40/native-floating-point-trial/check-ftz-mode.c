#include <xmmintrin.h>
#include <stdio.h>
#include <pthread.h>
static void *check(void *unused) {
 volatile float tiny=0x1p-140f,half=.5f,normal=1e-5f,twice=2.f;
 volatile float sub=tiny*half,scaled=normal*twice;
 printf("csr=%x sub=%a normal=%a\n",_mm_getcsr(),(double)sub,(double)scaled);
 return unused;
}
int main(void) { pthread_t worker;check(0);if(pthread_create(&worker,0,check,0))return 2;pthread_join(worker,0); }
