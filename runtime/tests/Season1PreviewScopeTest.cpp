#include "../season1/preview_scope.h"
#include <cassert>
#include <thread>
#include <stdexcept>
#include <cstdio>
int main(){
 using season1::PreviewScope;
 assert(!PreviewScope::active());
 {PreviewScope outer;assert(PreviewScope::active());{PreviewScope inner;assert(PreviewScope::active());}assert(PreviewScope::active());
  std::thread other([]{assert(!PreviewScope::active());{PreviewScope isolated;assert(PreviewScope::active());}assert(!PreviewScope::active());});other.join();}
 assert(!PreviewScope::active());
 try{PreviewScope scope;throw std::runtime_error("test unwind");}catch(const std::runtime_error&){}
 assert(!PreviewScope::active());std::puts("Season 1 preview scope: nested, thread and exception boundaries passed");
}
