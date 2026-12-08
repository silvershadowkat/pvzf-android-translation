// The authored Challenge card starts a season choice without opening the hidden 4.2 menu.
#include <atomic>
static jmethodID chooseAbyssSeasonJava=nullptr;
static std::atomic<int> season1Decision{0};
static uint32_t season1ChoiceButton=0;
static M season1ChoiceMethod=nullptr;
static bool season1Click(P button,M info){
 if(name(call(button,"get_gameObject"))!="AbyssLevel")return false;
 release(season1ChoiceButton);season1ChoiceButton=il2cpp_gchandle_new(button,false);season1ChoiceMethod=info;
 if(JNIEnv* e=env()){e->CallStaticVoidMethod(bridge,chooseAbyssSeasonJava);if(e->ExceptionCheck()){e->ExceptionDescribe();e->ExceptionClear();season1Decision.store(2);}}
 else season1Decision.store(2);
 return true;
}
static void season1ChoiceTick(){
 int decision=season1Decision.exchange(0);if(!decision)return;
 P button=target(season1ChoiceButton);M method=season1ChoiceMethod;
 if(decision==1&&alive(button))oldClick(button,method);
 release(season1ChoiceButton);season1ChoiceMethod=nullptr;
}
extern "C" JNIEXPORT void JNICALL Java_com_silvershadow_pvzf_EnglishActivity_continueCurrentAbyss(JNIEnv*,jclass){season1Decision.store(1);}
extern "C" JNIEXPORT void JNICALL Java_com_silvershadow_pvzf_EnglishActivity_cancelAbyssChoice(JNIEnv*,jclass){season1Decision.store(2);}
static void (*originalSeason1MenuAwake)(P,M)=nullptr;
static void season1MenuAwake(P self,M m){
 originalSeason1MenuAwake(self,m);
 P go=call(self,"get_gameObject");std::string id=name(go);
 if(id!="ChallengeMenu"&&id!="ChallengeMenu(Clone)")return;
 P args[]={str("Levels/FirstBtns/AbyssLevel")};P child=call(call(go,"get_transform"),"Find",1,args);P entry=call(child,"get_gameObject");
 if(!alive(entry)){LOG("Season 1 entry prefab unavailable");return;}
 bool visible=true;P state[]={&visible};call(entry,"SetActive",1,state);label(entry,"Abyss");
 bool enabled=value<bool>(call(self,"get_Interactable"));call(self,"GetCol");P interaction[]={&enabled};call(self,"set_Interactable",1,interaction);
 LOG("Season 1 entry enabled in the authored Challenge menu");
}
static void initializeSeason1Choice(){if(!chooseAbyssSeasonJava)return;hook(cls("","BaseMenu"),"Awake",0,(P)season1MenuAwake,(P*)&originalSeason1MenuAwake);}
