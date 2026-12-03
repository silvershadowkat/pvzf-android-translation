#pragma once
#include <cstddef>
#include <string>
namespace english {
// Match parsed labels only. Callers must check PlantDataMenu ancestry before using the key.
inline const char* plantPanelLabel(const char16_t* text,int length){
 if(!text||length<1||length>32)return nullptr;
 struct Label {const char16_t* source;const char* key;};
 static const Label labels[]={
  {u"伤害增幅","伤害增幅_plantstats"},
  {u"属性倒计时","属性倒计时_plantstats"},
  {u"属性倒计速率","属性倒计速率_plantstats"},
  {u"生产间隔","生产间隔_plantstats"},
  {u"攻速加成","攻速加成_plantstats"},
  {u"光照等级","光照等级_plantstats"},
  {u"磁力数量","磁力数量_plantstats"},
  {u"诅咒任务","诅咒任务_plantstats"}
 };
 for(const auto& label:labels){auto n=std::char_traits<char16_t>::length(label.source);if(n==static_cast<size_t>(length)&&!std::char_traits<char16_t>::compare(text,label.source,n))return label.key;}
 return nullptr;
}
}
