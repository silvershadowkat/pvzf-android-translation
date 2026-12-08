// Version-specific 3.0.1 display bridge. Unity calls stay on its attached thread.
// No game offsets, gameplay string keys, or save structures are rewritten here.
#include <jni.h>
#include <dlfcn.h>
#include <android/log.h>
#include <dobby.h>
#include <string>
#include <unordered_map>
#include <cstring>
#include <mutex>
#include "common/field_access.h"
#include "common/display_cache.h"

using P=void*;
using M=const void*;
#define LOG(...) __android_log_print(ANDROID_LOG_INFO,"PvZFEnglish",__VA_ARGS__)
#define API(ret,name,args) static ret (*name) args
API(P,il2cpp_domain_get,());
API(P*,il2cpp_domain_get_assemblies,(P,size_t*));
API(P,il2cpp_assembly_get_image,(P));
API(P,il2cpp_class_from_name,(P,const char*,const char*));
API(M,il2cpp_class_get_method_from_name,(P,const char*,int));
API(M,il2cpp_class_get_methods,(P,P*));
API(const char*,il2cpp_method_get_name,(M));
API(uint32_t,il2cpp_method_get_param_count,(M));
API(P,il2cpp_method_get_param,(M,uint32_t));
API(char*,il2cpp_type_get_name,(P));
API(void,il2cpp_free,(P));
API(P,il2cpp_class_get_type,(P));
API(P,il2cpp_type_get_object,(P));
API(P,il2cpp_object_get_class,(P));
API(P,il2cpp_class_get_field_from_name,(P,const char*));
API(void,il2cpp_field_get_value,(P,P,P));
API(void,il2cpp_field_set_value,(P,P,P));
API(void,il2cpp_field_set_value_object,(P,P,P));
API(void,il2cpp_field_static_get_value,(P,P));
API(void,il2cpp_field_static_set_value,(P,P));
API(uintptr_t,il2cpp_array_length,(P));
API(P,il2cpp_value_box,(P,P));
API(P,il2cpp_runtime_invoke,(M,P,P*,P*));
API(P,il2cpp_string_new_utf16,(const char16_t*,int32_t));
API(const char16_t*,il2cpp_string_chars,(P));
API(int32_t,il2cpp_string_length,(P));
API(uint32_t,il2cpp_gchandle_new,(P,bool));
API(P,il2cpp_gchandle_get_target,(uint32_t));
API(void,il2cpp_gchandle_free,(uint32_t));

static JavaVM* vm;
static jclass bridge;
static jmethodID translateJava;

static std::unordered_map<std::string,P> classes;
static std::mutex classMutex;
static JNIEnv* env(){JNIEnv* e=nullptr;if(vm->GetEnv((P*)&e,JNI_VERSION_1_6)!=JNI_OK)return nullptr;return e;}
static P cls(const char* ns,const char* name){
    std::lock_guard<std::mutex> lock(classMutex);
    std::string key=std::string(ns)+"."+name;auto found=classes.find(key);if(found!=classes.end())return found->second;
    size_t n=0;P* as=il2cpp_domain_get_assemblies(il2cpp_domain_get(),&n);
    for(size_t i=0;i<n;i++)if(P c=il2cpp_class_from_name(il2cpp_assembly_get_image(as[i]),ns,name)){classes[key]=c;return c;}
    classes[key]=nullptr;return nullptr;
}
// IL2CPP class/method/field metadata is stable for this process. Cache metadata,
// never scene objects or input-field ancestry (which can change on reparenting).
static M method(P c,const char* name,int n){
    if(!c)return nullptr;
    static thread_local std::unordered_map<P,std::unordered_map<std::string,M>> cache;
    auto& entries=cache[c];std::string key=std::string(name)+":"+std::to_string(n);
    auto it=entries.find(key);if(it!=entries.end())return it->second;
    return entries[key]=il2cpp_class_get_method_from_name(c,name,n);
}
static P fieldInfo(P c,const char* name){
    if(!c)return nullptr;
    static thread_local std::unordered_map<P,std::unordered_map<std::string,P>> cache;
    auto& entries=cache[c];auto it=entries.find(name);if(it!=entries.end())return it->second;
    return entries[name]=il2cpp_class_get_field_from_name(c,name);
}
static M overload(P c,const char* name,std::initializer_list<const char*> types){
    if(!c)return nullptr;
    static thread_local std::unordered_map<P,std::unordered_map<std::string,M>> cache;
    auto& entries=cache[c];std::string key=name;for(auto t:types){key+='|';key+=t;}
    auto cached=entries.find(key);if(cached!=entries.end())return cached->second;
    P it=nullptr;
    while(M m=il2cpp_class_get_methods(c,&it)){
        if(strcmp(il2cpp_method_get_name(m),name)||il2cpp_method_get_param_count(m)!=types.size())continue;
        bool ok=true;int i=0;for(auto wanted:types){char* got=il2cpp_type_get_name(il2cpp_method_get_param(m,i++));if(!got||strcmp(got,wanted))ok=false;if(got)il2cpp_free(got);}
        if(ok)return entries[key]=m;
    }return entries[key]=nullptr;
}
static P call(M m,P obj=nullptr,P* args=nullptr){
    if(!m)return nullptr;P exception=nullptr;P value=il2cpp_runtime_invoke(m,obj,args,&exception);
    if(exception){static int errors=0;if(errors++<12)LOG("Managed call failed: %s",il2cpp_method_get_name(m));return nullptr;}return value;
}
static P call(P o,const char* name,int n=0,P* args=nullptr){return o?call(method(il2cpp_object_get_class(o),name,n),o,args):nullptr;}
template<class T>static T field(P o,const char* name){T result{};if(o)if(P f=fieldInfo(il2cpp_object_get_class(o),name))il2cpp_field_get_value(o,f,&result);return result;}
template<class T>static void setfield(P o,const char* name,T v){if(o)if(P f=fieldInfo(il2cpp_object_get_class(o),name))english::writeValueField(il2cpp_field_set_value,o,f,v);}
static void setreffield(P o,const char* name,P v){if(o)if(P f=fieldInfo(il2cpp_object_get_class(o),name))english::writeObjectField(il2cpp_field_set_value_object,o,f,v);}
static P stat(const char* c,const char* name){P result=nullptr;P k=cls("",c);if(k)if(P f=fieldInfo(k,name))il2cpp_field_static_get_value(f,&result);return result;}
static P type(P c){return c?il2cpp_type_get_object(il2cpp_class_get_type(c)):nullptr;}
static english::DisplayCache displayCache;
static bool displayCandidate(P text){
    if(!text)return false;
    const char16_t* chars=il2cpp_string_chars(text);int n=il2cpp_string_length(text);
    for(int i=0;i<n;++i)if(chars[i]>=0x3400&&chars[i]<=0x9fff)return true;
    return false;
}
static P translated(P text){
    if(!text)return text;int n=il2cpp_string_length(text);if(n>16384)return text;
    const char16_t* ch=il2cpp_string_chars(text);bool cjk=false;for(int i=0;i<n;i++)if(ch[i]>=0x3400&&ch[i]<=0x9fff){cjk=true;break;}if(!cjk)return text;
    std::u16string key(ch,n);uint32_t cached=0;
    if(displayCache.get(key,cached))return cached?il2cpp_gchandle_get_target(cached):text;
    JNIEnv* e=env();if(!e)return text;
    bool succeeded=true;
    jstring input=e->NewString((const jchar*)ch,n);
    if(!input){if(e->ExceptionCheck())e->ExceptionClear();return text;}
    jstring output=(jstring)e->CallStaticObjectMethod(bridge,translateJava,input);
    P result=text;
    if(e->ExceptionCheck()){e->ExceptionClear();succeeded=false;}
    else if(output){
        const jchar* chars=e->GetStringChars(output,nullptr);
        if(!chars){if(e->ExceptionCheck())e->ExceptionClear();succeeded=false;}
        else {
            int size=e->GetStringLength(output);
            if(size!=n||memcmp(chars,ch,size*sizeof(jchar)))result=il2cpp_string_new_utf16((const char16_t*)chars,size);
            e->ReleaseStringChars(output,chars);
        }
    }
    if(output)e->DeleteLocalRef(output);e->DeleteLocalRef(input);
    if(!result)return text;
    if(succeeded){
        size_t bytes=4*key.size()+2*(result==text?0:il2cpp_string_length(result));
        if(bytes<=displayCache.maxBytes()){
            uint32_t handle=result==text?0:il2cpp_gchandle_new(result,false);
            if(result==text||handle)displayCache.put(std::move(key),handle,bytes,
                [](uint32_t h){if(h)il2cpp_gchandle_free(h);});
        }
    }
    return result;
}
static bool editable(P o){for(P c:{cls("TMPro","TMP_InputField"),cls("UnityEngine.UI","InputField")}){if(!c)continue;P args[]={type(c)};if(call(overload(cls("UnityEngine","Component"),"GetComponentInParent",{"System.Type"}),o,args))return true;}return false;}

using Tick=void(*)(P,M);
using Event=void(*)(P,P,M);
static Tick oldParse=nullptr;
static Event oldPopulate=nullptr;
static void parseText(P o,M m){
    static bool first=true;if(first){first=false;LOG("Render callback reached");}
    // Translate the rendering input only, then restore the source text and input
    // mode. Code reading a puzzle label still receives its original resource key.
    P source=call(o,"get_text");
    // Most HUD updates contain only English/numbers. Do not inspect ancestors,
    // cross JNI, or run display rules for those.
    if(!displayCandidate(source)||editable(o)){oldParse(o,m);return;}
    P english=translated(source);
    if(english==source){oldParse(o,m);return;}
    P original=field<P>(o,"m_text");int input=field<int>(o,"m_inputSource");
    setreffield(o,"m_text",english);setfield(o,"m_inputSource",3);
    oldParse(o,m);
    setreffield(o,"m_text",original);setfield(o,"m_inputSource",input);
    setfield(o,"m_IsTextBackingStringDirty",false);
}
static void populateText(P o,P helper,M m){
    P original=field<P>(o,"m_Text");
    if(!displayCandidate(original)||editable(o)){oldPopulate(o,helper,m);return;}
    setreffield(o,"m_Text",translated(original));oldPopulate(o,helper,m);setreffield(o,"m_Text",original);
}
static bool hook(P c,const char* name,int count,P replacement,P* original){M m=method(c,name,count);if(!m||!*(P*)m){LOG("Missing hook %s",name);return false;}Dl_info info{};dladdr(*(P*)m,&info);LOG("Target %s: RVA=%llx next=%p",name,(unsigned long long)((uintptr_t)*(P*)m-(uintptr_t)info.dli_fbase),((P*)m)[1]);int result=DobbyHook(*(P*)m,replacement,original);LOG("Hook %s: %d",name,result);return result==0;}
static bool bind(P lib){
#define LOAD(name) name=reinterpret_cast<decltype(name)>(dlsym(lib,#name));if(!name){LOG("Missing API %s",#name);return false;}
    LOAD(il2cpp_domain_get) LOAD(il2cpp_domain_get_assemblies) LOAD(il2cpp_assembly_get_image)
    LOAD(il2cpp_class_from_name) LOAD(il2cpp_class_get_method_from_name) LOAD(il2cpp_class_get_methods)
    LOAD(il2cpp_method_get_name) LOAD(il2cpp_method_get_param_count) LOAD(il2cpp_method_get_param)
    LOAD(il2cpp_type_get_name) LOAD(il2cpp_free) LOAD(il2cpp_class_get_type) LOAD(il2cpp_type_get_object)
    LOAD(il2cpp_object_get_class) LOAD(il2cpp_class_get_field_from_name) LOAD(il2cpp_field_get_value)
    LOAD(il2cpp_field_set_value) LOAD(il2cpp_field_set_value_object) LOAD(il2cpp_field_static_get_value) LOAD(il2cpp_field_static_set_value) LOAD(il2cpp_array_length) LOAD(il2cpp_value_box) LOAD(il2cpp_runtime_invoke)
       LOAD(il2cpp_string_new_utf16)
    LOAD(il2cpp_string_chars) LOAD(il2cpp_string_length) LOAD(il2cpp_gchandle_new) LOAD(il2cpp_gchandle_get_target)
    LOAD(il2cpp_gchandle_free)
#undef LOAD
    return true;
}

#include "season1_host.inc"
#include "abyss_ghost_fix.inc"
#include "almanac_card_labels.inc"
#ifdef PVZF301_DIAGNOSTICS
#include "abyss_diagnostics.inc"
#endif
static void initialize(){
    if(!cls("","GameAPP")||!cls("TMPro","TMP_Text")){LOG("Unexpected 3.0.1 schema; display hooks disabled");return;}
    hook(cls("TMPro","TMP_Text"),"ParseInputText",0,(P)parseText,(P*)&oldParse);
    hook(cls("UnityEngine.UI","Text"),"OnPopulateMesh",1,(P)populateText,(P*)&oldPopulate);
    initializeAbyssGhostFix();
    initializeSeason1Host();
    initializeAlmanacCardLabels();
#ifdef PVZF301_DIAGNOSTICS
    initializeAbyssDiagnostics();
#endif
    LOG("3.0.1 display and scoped Abyss ghost hooks ready; modern saves isolated");
}
static std::once_flag ready;
static int (*originalInit)(const char*)=nullptr;
static int (*originalInit16)(const char16_t*)=nullptr;
static int runtimeInit(const char* domain){int result=originalInit(domain);if(result)std::call_once(ready,initialize);return result;}
static int runtimeInit16(const char16_t* domain){int result=originalInit16(domain);if(result)std::call_once(ready,initialize);return result;}
extern "C" JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* v,P){vm=v;return JNI_VERSION_1_6;}
extern "C" JNIEXPORT void JNICALL Java_com_silvershadow_pvzf_EnglishActivity_startRuntime(JNIEnv* e,jclass c){
    static std::once_flag started;
    std::call_once(started,[&]{
        prepareSeason1Host(e);
        if(e->ExceptionCheck())return;
        bridge=(jclass)e->NewGlobalRef(c);
        translateJava=e->GetStaticMethodID(c,"translate","(Ljava/lang/String;)Ljava/lang/String;");
        if(e->ExceptionCheck())return;
        P lib=dlopen("libil2cpp.so",RTLD_NOW|RTLD_NOLOAD);
        if(!translateJava||!lib||!bind(lib)||DobbyHook(dlsym(lib,"il2cpp_init"),(P)runtimeInit,(P*)&originalInit)!=0||DobbyHook(dlsym(lib,"il2cpp_init_utf16"),(P)runtimeInit16,(P*)&originalInit16)!=0){
            e->ThrowNew(e->FindClass("java/lang/IllegalStateException"),"Cannot install 3.0.1 display hooks");return;
        }
        LOG("3.0.1 initialization hooks installed before Unity startup");
    });
}
