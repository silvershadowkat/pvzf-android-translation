// Independent Season 1 host integration. Original game methods and saves stay in the legacy process.
#include <atomic>
#include <cstdlib>
static std::atomic<int> season1Action{0};
static jclass season1Host=nullptr;
static jmethodID season1Exit=nullptr,season1Controls=nullptr;
static std::u16string season1Root;
static uint32_t season1RootHandle=0;
static P persistentSeason1Root(M){return il2cpp_gchandle_get_target(season1RootHandle);}
#include "preview_scope.h"
static bool (*oldSeason1Unlock)(int,M)=nullptr;
static bool season1BookUnlock(int seed,M m){return season1::PreviewScope::active()&&seed>=0?true:oldSeason1Unlock(seed,m);}
static void requestSeason1Action(JNIEnv*,jclass,jint action){if(action==1)season1Action.store(action);}
static void prepareSeason1Host(JNIEnv* e){
 jclass host=e->FindClass("com/silvershadow/pvzf/legacy/LegacyUnityActivity");
 if(!host)return;
 jmethodID storage=e->GetStaticMethodID(host,"storagePath","()Ljava/lang/String;");
 jstring root=storage?(jstring)e->CallStaticObjectMethod(host,storage):nullptr;
 if(e->ExceptionCheck())return;
 if(!root){e->ThrowNew(e->FindClass("java/lang/IllegalStateException"),"Season 1 storage unavailable");return;}
 const jchar* chars=e->GetStringChars(root,nullptr);if(!chars)return;
 season1Root.assign((const char16_t*)chars,e->GetStringLength(root));e->ReleaseStringChars(root,chars);e->DeleteLocalRef(root);
 if(season1Root.size()<20||season1Root.substr(season1Root.size()-20)!=u"/files/abyss-season1"){
  e->ThrowNew(e->FindClass("java/io/IOException"),"Invalid Season 1 storage root");return;
 }
 season1Controls=e->GetStaticMethodID(host,"showLegacyControls","(Z)V");
 if(e->ExceptionCheck())return;
 season1Exit=e->GetStaticMethodID(host,"requestExit","()V");
 if(e->ExceptionCheck())return;
 season1Host=(jclass)e->NewGlobalRef(host);
 if(e->ExceptionCheck())return;
 JNINativeMethod method{const_cast<char*>("dispatchAction"),const_cast<char*>("(I)V"),(void*)requestSeason1Action};
 if(e->RegisterNatives(host,&method,1)!=0||!season1Exit)return;
 e->DeleteLocalRef(host);
}
// The stock S1 entrance requires Adventure 45. Supply that prerequisite only in
// this isolated process. Abyss inventory, currency, levels and buffs are untouched.
static bool prepareSeason1Prerequisite(){
 P game=cls("","GameAPP"),completed=stat("GameAPP","advLevelCompleted");
 if(!completed||il2cpp_array_length(completed)<46)return false;
 M set=overload(cls("System","Array"),"SetValue",{"System.Object","System.Int32"});
 bool yes=true;P boxed=il2cpp_value_box(cls("System","Boolean"),&yes);if(!set||!boxed)return false;
 for(int level=0;level<=45;++level){P args[]={boxed,&level};P exception=nullptr;il2cpp_runtime_invoke(set,completed,args,&exception);if(exception)return false;}
 for(const char* name:{"advantureLevel","advantureZhouMu"}){
  P f=fieldInfo(game,name);if(!f)return false;int value=0;il2cpp_field_static_get_value(f,&value);
  int minimum=strcmp(name,"advantureLevel")==0?46:1;
  if(value<minimum)il2cpp_field_static_set_value(f,&minimum);
 }
 LOG("Season 1 Adventure prerequisite ready; Abyss progression preserved");return true;
}
static void openSeason1Menu(){if(!prepareSeason1Prerequisite()){LOG("Season 1 prerequisite schema mismatch; stopping before gameplay");std::abort();}call(method(cls("","UIMgr"),"EnterAbyssMenu",0));}
static bool season1Started=false;
static int season1MenuDelay=0;
static bool season1InitialNotice=true;
static int season1NoticeDelay=0;
static Tick originalSeason1Start=nullptr,originalSeason1Update=nullptr;
static void (*originalSeason1Main)(M)=nullptr;
static void season1Start(P o,M m){originalSeason1Start(o,m);season1Started=true;season1NoticeDelay=2;}
static void setSeason1Controls(bool visible){if(JNIEnv* e=env())e->CallStaticVoidMethod(season1Host,season1Controls,jboolean(visible));}
static void (*originalSeason1AbyssMenu)(M)=nullptr;
static void season1AbyssMenu(M m){originalSeason1AbyssMenu(m);setSeason1Controls(true);}
static void season1Main(M m){originalSeason1Main(m);setSeason1Controls(true);if(season1Started){JNIEnv* e=env();if(e&&season1Host&&season1Exit)e->CallStaticVoidMethod(season1Host,season1Exit);}}
static Tick originalSeason1BoardStart=nullptr;
static void season1BoardStart(P o,M m){originalSeason1BoardStart(o,m);setSeason1Controls(false);}
static Tick originalSeason1Pop=nullptr;
static void season1Pop(P o,M m){originalSeason1Pop(o,m);if(season1Started&&season1InitialNotice){season1InitialNotice=false;season1MenuDelay=2;}}
static void season1Update(P o,M m){originalSeason1Update(o,m);
 if(season1NoticeDelay>0&&--season1NoticeDelay==0&&season1InitialNotice){P manager=stat("GameAPP","UIManager"),items=call(manager,"Peak");int zero=0;P index[]={&zero};P top=call(items,"get_Item",1,index);P go=call(top,"get_gameObject"),title=call(go,"get_name");std::u16string name;if(title)name.assign(il2cpp_string_chars(title),il2cpp_string_length(title));if(name.rfind(u"NoticePauseMenu",0)==0)call(manager,"Pop");else if(name.rfind(u"MainMenu",0)==0){season1InitialNotice=false;season1MenuDelay=2;}else season1NoticeDelay=2;}
if(season1MenuDelay>0&&--season1MenuDelay==0){openSeason1Menu();LOG("Independent Season 1 entry ready");}if(season1Action.exchange(0)==1){bool music=false,status=true;P args[]={&music,&status};call(method(cls("","UIMgr"),"EnterAlmanac",2),nullptr,args);}}
static void initializeSeason1Host(){
 P root=il2cpp_string_new_utf16(season1Root.data(),season1Root.size());season1RootHandle=il2cpp_gchandle_new(root,false);
 P unusedPath=nullptr;
 if(!season1RootHandle||!hook(cls("UnityEngine","Application"),"get_persistentDataPath",0,(P)persistentSeason1Root,&unusedPath)){
  LOG("Season 1 storage boundary failed; stopping before gameplay");std::abort();
 }
 hook(cls("","Lawnf"),"CheckIfPlantUnlock",1,(P)season1BookUnlock,(P*)&oldSeason1Unlock);
 hook(cls("","UIResourcesLoader"),"Pop",0,(P)season1Pop,(P*)&originalSeason1Pop);
 hook(cls("","Board"),"Start",0,(P)season1BoardStart,(P*)&originalSeason1BoardStart);
 hook(cls("","GameAPP"),"Start",0,(P)season1Start,(P*)&originalSeason1Start);
 hook(cls("","GameAPP"),"Update",0,(P)season1Update,(P*)&originalSeason1Update);
 hook(cls("","UIMgr"),"EnterAbyssMenu",0,(P)season1AbyssMenu,(P*)&originalSeason1AbyssMenu);
 hook(cls("","UIMgr"),"EnterMainMenu",0,(P)season1Main,(P*)&originalSeason1Main);
}
