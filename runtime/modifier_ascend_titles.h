#pragma once
#include <string>
#include <string_view>
namespace modifierTitles {
// Newer Gods records can construct their heading at runtime. These distinct
// Ascend names have no tier ambiguity; Vanguard still requires full records.
inline const char16_t* resolveAscendHeading(std::u16string_view heading, bool inAlmanac) {
    if (!inAlmanac || heading.size()>160) return nullptr;
    std::u16string key; key.reserve(heading.size()); bool tag=false;
    for (char16_t c:heading) {
        if(c==u'<'){tag=true;continue;} if(c==u'>'){tag=false;continue;}
        if(tag)continue; if(c>=u'A'&&c<=u'Z')c+=u'a'-u'A'; key+=c;
    }
    constexpr std::u16string_view prefix=u"qualitative change";
    if(key.compare(0,prefix.size(),prefix)!=0)return nullptr;
    size_t pos=prefix.size();
    while(pos<key.size()&&(key[pos]==u' '||key[pos]==u'-'||key[pos]==u':'||key[pos]==u'：'))++pos;
    size_t end=key.size();while(end>pos&&(key[end-1]==u' '||key[end-1]==u'\n'||key[end-1]==u'\r'))--end;
    std::u16string_view name(key.data()+pos,end-pos);
    struct Name {std::u16string_view source;const char16_t* title;};
    static constexpr Name names[]={
        {u"magneto",u"Ascend: Magneto"},{u"light shield",u"Ascend: Light Shield"},
        {u"swallowing",u"Ascend: Devour"},{u"fixed-point bombing",u"Ascend: Bombardment"},
        {u"micro-nuclear bomb",u"Ascend: Mini Nuke"},{u"micro nuclear bomb",u"Ascend: Mini Nuke"},
        {u"destruction",u"Ascend: Doom"},{u"densification",u"Ascend: Dense Fire"},
        {u"serial explosion",u"Ascend: Chain Blast"},{u"serial explosions",u"Ascend: Chain Blast"},
        {u"sharpshooter",u"Ascend: True Aim"},{u"saturation ejection",u"Ascend: Saturation"},
        {u"fire-bullet launcher",u"Ascend: Fire Launcher"},{u"fire bullet launcher",u"Ascend: Fire Launcher"},
        {u"armor-destroying heavy attack",u"Ascend: Armor Break"}
    };
    for(const auto& item:names)if(name==item.source)return item.title;
    return nullptr;
}
}
