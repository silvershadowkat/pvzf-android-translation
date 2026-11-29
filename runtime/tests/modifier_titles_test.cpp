#include "../modifier_titles.h"
#include "../modifier_ascend_titles.h"
#include <cassert>
#include <iostream>
using namespace modifierTitles;
int main(){
    const size_t count=sizeof(entries)/sizeof(entries[0]);
    for(size_t i=0;i<count;++i){
        assert(entries[i].title.size()>0&&entries[i].title.size()<80);
        if(i)assert(entries[i-1].source<entries[i].source);
        const char16_t* title=resolve(entries[i].source,u"：",true);
        assert(title&&std::u16string_view(title)==entries[i].title);
        assert(!resolve(entries[i].source,u"：",false));
        assert(!resolve(entries[i].source,u":",true));
        for(char16_t c:entries[i].title)assert(c<0x3400||c>0x9fff);
    }
    assert(std::u16string_view(resolve(u"狂战-铁卫：植物在右4列时，对僵尸额外造成30%伤害",u"：",true))==u"Vanguard");
    assert(std::u16string_view(resolve(u"狂战-铁卫：植物在右4列时，对僵尸额外造成100%伤害",u"：",true))==u"Vanguard - A");
    assert(std::u16string_view(resolve(u"狂战-铁卫：立即获得碾压保护、爆炸保护，并使全体植物立即获得25000护盾",u"：",true))==u"Vanguard - B");
    assert(std::u16string_view(resolve(u"铁卫-不灭之躯：植物在3格内造成伤害时可回复生命值和护盾（有上限）",u"：",true))==u"Vanguard - X");
    assert(!resolve(u"狂战-铁卫",u"：",true));
    assert(!resolve(u"狂战-铁卫：unrecognized effect",u"：",true));
    assert(!resolve(u"",u"：",true));
    assert(std::u16string_view(resolve(obsidianFormationSource,u"：",true))==u"Obsidian Formation");
    assert(std::u16string_view(resolveAscendHeading(u"<nobr>Qualitative change - Fire-bullet launcher</nobr>",true))==u"Ascend: Fire Launcher");
    assert(std::u16string_view(resolveAscendHeading(u"Qualitative Change: serial explosions",true))==u"Ascend: Chain Blast");
    assert(!resolveAscendHeading(u"Qualitative change - unknown",true));
    assert(!resolveAscendHeading(u"Vanguard",true));
    assert(!resolveAscendHeading(u"Qualitative change - Magneto",false));
    std::cout<<count<<" real title aliases passed; tiers, unknown inputs, separator and scope guards passed\n";
}
