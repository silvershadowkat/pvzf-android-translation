#include "modifier_titles.h"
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
    return oldModifierBefore(source,separator,m);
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
    return str("Obsidian Formation:\nObsidian Jugger-nut: While on the lawn, all Obsidian plants take reduced final damage based on the number of different Obsidian plants present.");
}
static void initializeModifierDisplay(){
    P menu=cls("","AlmanacBuffMenu"),lawn=cls("","Lawnf");
    if(overload(lawn,"Before",{"System.String","System.String"})&&
       method(menu,"InitCards",0)&&method(menu,"OnCardClick",2)&&
       fieldInfo(menu,"buffTitle")&&fieldInfo(menu,"cardInfos")){
        if(hook(lawn,"Before",2,(P)modifierBefore,(P*)&oldModifierBefore)){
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
