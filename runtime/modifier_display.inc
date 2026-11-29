#include "modifier_titles.h"
#include "modifier_ascend_titles.h"
// Scope the shared string helper to the two Modifier Almanac display paths.
// Other callers, enum identifiers and complete descriptions stay untouched.
static thread_local unsigned modifierAlmanacDepth=0;
struct ModifierAlmanacScope {
    ModifierAlmanacScope(){++modifierAlmanacDepth;}
    ~ModifierAlmanacScope(){--modifierAlmanacDepth;}
};
static P (*oldModifierBefore)(P,P,M)=nullptr;
static void (*oldModifierInitCards)(P,M)=nullptr;
static void (*oldModifierCardClick)(P,P,bool,M)=nullptr;
static P modifierBefore(P source,P separator,M m){
    if(source&&separator&&modifierAlmanacDepth){
        std::u16string_view text(il2cpp_string_chars(source),il2cpp_string_length(source));
        std::u16string_view split(il2cpp_string_chars(separator),il2cpp_string_length(separator));
        if(const char16_t* title=modifierTitles::resolve(text,split,true))
            return il2cpp_string_new_utf16(title,std::char_traits<char16_t>::length(title));
    }
    P heading=oldModifierBefore(source,separator,m);
    if(heading&&modifierAlmanacDepth&&sameText(separator,u"：")){
        // Exact, distinct headings only, after the original split. The full
        // description and original enum/source strings are never rewritten.
        P display=translated(heading);
        if(display)if(const char16_t* title=modifierTitles::resolveAscendHeading(
                std::u16string_view(il2cpp_string_chars(display),il2cpp_string_length(display)),true))
            return il2cpp_string_new_utf16(title,std::char_traits<char16_t>::length(title));
    }
    return heading;
}
static void modifierInitCards(P self,M m){
    ModifierAlmanacScope scope;oldModifierInitCards(self,m);
}
static void modifierCardClick(P self,P card,bool playSound,M m){
    ModifierAlmanacScope scope;oldModifierCardClick(self,card,playSound,m);
}
// A display-only fallback for one missing native 4.1 modifier description.
// The boxed enum and native unknown-result guard prevent relabeling other IDs.
static P modifierUltiClass=nullptr;
static P (*oldModifierText)(P,P,M)=nullptr;
static P modifierText(P self,P buff,M m){
    P result=oldModifierText(self,buff,m);
    if(!buff||il2cpp_object_get_class(buff)!=modifierUltiClass)return result;
    if(*static_cast<int*>(il2cpp_object_unbox(buff))!=52)return result;
    if(!sameText(result,u"未知索引")&&!sameText(result,u"Unknown Modifier ID"))return result;
    // Blooms 4.1 ultimateBuffs[52]. No gameplay value or dictionary is changed.
    return il2cpp_string_new_utf16(modifierTitles::obsidianFormationSource.data(),modifierTitles::obsidianFormationSource.size());
}
static void initializeModifierDisplay(){
    P menu=cls("","AlmanacBuffMenu"),lawn=cls("Core","Lawnf");
    M before=overload(lawn,"Before",{"System.String","System.String"});
    if(before&&*(P*)before&&
       method(menu,"InitCards",0)&&method(menu,"OnCardClick",2)&&
       fieldInfo(menu,"buffTitle")&&fieldInfo(menu,"cardInfos")){
        // Core.Lawnf also has a (string,char) overload. Bind the checked method,
        // never whichever same-arity overload happens to appear first.
        int result=DobbyHook(*(P*)before,(P)modifierBefore,(P*)&oldModifierBefore);
        LOG("Hook Core.Lawnf.Before(string,string): %d",result);
        if(result==0){
            hook(menu,"InitCards",0,(P)modifierInitCards,(P*)&oldModifierInitCards);
            hook(menu,"OnCardClick",2,(P)modifierCardClick,(P*)&oldModifierCardClick);
        }
    }else LOG("Modifier Almanac titles: unexpected schema; disabled");
    P k=cls("","UltiBuff");
    if(!k||!fieldInfo(k,"堡垒1")||!overload(cls("","TravelMgr"),"GetText",{"System.Object"})){
        LOG("Modifier display fallback: unexpected schema; disabled");return;
    }
    modifierUltiClass=k;
    hook(cls("","TravelMgr"),"GetText",1,(P)modifierText,(P*)&oldModifierText);
}
