#include "../input_text_policy.h"
#include <cassert>
#include <iostream>
int main(){
 int input=0,value=0,placeholder=0,other=0;
 assert(!english::preserveInputValue(nullptr,nullptr,&value));
 assert(english::preserveInputValue(&input,&placeholder,&value));
 assert(english::preserveInputValue(&input,nullptr,&value));
 assert(english::preserveInputValue(&input,&other,&value));
 assert(!english::preserveInputValue(&input,&placeholder,&placeholder));
 assert(english::sandboxSunPrompt("SetSun",u"设置阳光数",5));
 assert(english::sandboxSunPrompt("SetSun",u"设置阳光数\u200b",6));
 assert(english::sandboxSunPrompt("SetDropSunCount",u"植物掉落阳光数",7));
 assert(!english::sandboxSunPrompt("OtherInput",u"设置阳光数",5));
 assert(!english::sandboxSunPrompt("SetSun",u"123",3));
 assert(!english::sandboxSunPrompt("SetSun",u"设置阳光数1",6));
 assert(!english::sandboxSunPrompt("SetSun",u"设置阳光数\n",6));
 std::cout<<"Input values protected; only the referenced placeholder is translatable\n";
}
