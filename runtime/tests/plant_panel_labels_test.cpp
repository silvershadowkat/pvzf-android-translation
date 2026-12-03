#include "../plant_panel_labels.h"
#include <cassert>
#include <cstring>
#include <iostream>
int main(){
 struct Case {const char16_t* source;const char* key;};
 const Case cases[]={
  {u"伤害增幅","伤害增幅_plantstats"},
  {u"属性倒计时","属性倒计时_plantstats"},
  {u"属性倒计速率","属性倒计速率_plantstats"},
  {u"生产间隔","生产间隔_plantstats"},
  {u"攻速加成","攻速加成_plantstats"},
  {u"光照等级","光照等级_plantstats"},
  {u"磁力数量","磁力数量_plantstats"},
  {u"诅咒任务","诅咒任务_plantstats"}
 };
 for(const auto& c:cases){
  int size=std::char_traits<char16_t>::length(c.source);
  auto result=english::plantPanelLabel(c.source,size);
  assert(result&&!std::strcmp(result,c.key));
  assert(!english::plantPanelLabel(c.source,size-1));
  std::u16string combined=c.source;combined+=u"：137";
  assert(!english::plantPanelLabel(combined.data(),combined.size()));
 }
 assert(!english::plantPanelLabel(nullptr,4));
 assert(!english::plantPanelLabel(u"",0));
 assert(!english::plantPanelLabel(u"攻击力",3));
 assert(!english::plantPanelLabel(u"Attack Power",12));
 assert(!english::plantPanelLabel(u"属性计数",4));
 std::u16string large(10000,u'攻');assert(!english::plantPanelLabel(large.data(),large.size()));
 std::cout<<"8 scoped labels, prefix/full-record rejection and bounds passed\n";
}
