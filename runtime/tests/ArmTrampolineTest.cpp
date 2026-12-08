#include <cstdio>
#include <cstdint>
#include <dobby.h>
#include <vector>
#include <new>
#include <cstring>
#include "InterceptEntry.h"
#include "PlatformUnifiedInterface/MemoryAllocator.h"
extern "C" void armTarget(int*,const void*);
asm(".text\n.arm\n.align 2\n.global armTarget\n.type armTarget,%function\narmTarget:\npush {r4,r5,r6,r7,fp,lr}\nsub sp,sp,#8\nldr r5,1f\nmov r4,r0\nadd r5,pc,r5\nldr r5,[r4]\nadd r5,r5,#5\nstr r5,[r4]\nadd sp,sp,#8\npop {r4,r5,r6,r7,fp,pc}\n1: .word 0\n.size armTarget,.-armTarget\n");
static void(*original)(int*,const void*);
static void replacement(int* n,const void* m){original(n,m);}
int main(){
 alignas(InterceptEntry) unsigned char storage[sizeof(InterceptEntry)];
 memset(storage,2,sizeof(storage));
 auto entry=new(storage) InterceptEntry(kFunctionInlineHook,(uintptr_t)armTarget);
 if(*(unsigned char*)&entry->thumb_mode!=0){puts("Uninitialized ARM execution state rejected");return 6;}
 entry->~InterceptEntry();memset(storage,2,sizeof(storage));
 entry=new(storage) InterceptEntry(kFunctionInlineHook,(uintptr_t)armTarget+1);
 if(*(unsigned char*)&entry->thumb_mode!=1||entry->patched_addr!=(uintptr_t)armTarget)return 7;
 entry->~InterceptEntry();
 MemoryAllocator::SharedAllocator()->allocateExecMemory(2);int n=2;armTarget(&n,nullptr);if(n!=7)return 1;int status=DobbyHook((void*)armTarget,(void*)replacement,(void**)&original);printf("hook=%d original=%p\n",status,(void*)original);fflush(stdout);if(status)return 2;auto p=(uint32_t*)((uintptr_t)original&~uintptr_t(1));for(int i=0;i<8;++i)printf("%08x ",p[i]);puts("");fflush(stdout);if((uintptr_t)original%4){puts("Unaligned ARM trampoline rejected");return 5;}for(int i=0;i<100;++i){n=i;armTarget(&n,nullptr);if(n!=i+5)return 3;}DobbyDestroy((void*)armTarget);n=2;armTarget(&n,nullptr);if(n!=7)return 4;puts("ARM passthrough, hooked call and restoration passed");}
