#pragma once
namespace season1 {
// The book may preview locked cards. This scope never changes saved unlocks.
class PreviewScope {
 inline static thread_local unsigned depth_=0;
public:
 PreviewScope(){++depth_;}
 ~PreviewScope(){--depth_;}
 PreviewScope(const PreviewScope&)=delete;
 PreviewScope& operator=(const PreviewScope&)=delete;
 static bool active(){return depth_!=0;}
};
}
