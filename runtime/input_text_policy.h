#pragma once
#include <cstring>
#include <string>
namespace english {
// Input values remain source text. A separately referenced placeholder is UI prose.
inline bool preserveInputValue(const void* input,const void* placeholder,const void* text){
 return input && (!placeholder || placeholder!=text);
}
// These two integer inputs ship instructions as their initial value. TMP appends
// a zero-width caret character. Match only their known prompt and object identity.
inline bool sandboxSunPrompt(const char* objectName,const char16_t* text,int length){
 if(!objectName||!text)return false;
 const char16_t* expected=nullptr;
 if(!std::strcmp(objectName,"SetSun"))expected=u"设置阳光数";
 else if(!std::strcmp(objectName,"SetDropSunCount"))expected=u"植物掉落阳光数";
 if(!expected)return false;
 auto size=std::char_traits<char16_t>::length(expected);
 return (length==static_cast<int>(size)||(length==static_cast<int>(size+1)&&text[size]==u'\u200b'))
  && !std::char_traits<char16_t>::compare(text,expected,size);
}
}
