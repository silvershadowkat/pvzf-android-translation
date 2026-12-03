#include <fstream>
#include <sstream>
#include "panel_cases.h"
namespace panelaudit {
static std::string utf8(P text){if(!text)return "";JNIEnv* e=env();if(!e)return "";jstring s=e->NewString((const jchar*)il2cpp_string_chars(text),il2cpp_string_length(text));const char* v=e->GetStringUTFChars(s,nullptr);std::string r=v?v:"";if(v)e->ReleaseStringUTFChars(s,v);e->DeleteLocalRef(s);return r;}
static std::string quote(const std::string& s){std::string r="\"";for(unsigned char c:s){if(c=='\\'||c=='\"'){r+='\\';r+=c;}else if(c=='\n')r+="\\n";else if(c=='\r')r+="\\r";else if(c=='\t')r+="\\t";else if(c>=32)r+=c;}return r+"\"";}
static std::string rendered(P text){
 if(!text)return "";std::u16string source(il2cpp_string_chars(text),il2cpp_string_length(text));std::string result;
 for(size_t start=0;start<source.size();){size_t end=source.find(u'\n',start);if(end==std::u16string::npos)end=source.size();auto line=source.substr(start,end-start);auto split=line.find(u'：');
  if(split!=std::u16string::npos){auto label=line.substr(0,split),value=line.substr(split+1);const char* scoped=english::plantPanelLabel(label.data(),label.size());P key=scoped?str(scoped):il2cpp_string_new_utf16(label.data(),label.size());if(!result.empty())result+='\n';result+=utf8(translated(key))+": "+utf8(translated(il2cpp_string_new_utf16(value.data(),value.size())));}
  start=end+1;
 }return result;
}
static bool stopped=false,started=false;static size_t at=0;static int profile=0;static uint32_t ph=0,mh=0;static std::ofstream output;
static void tick(){
 if(stopped)return;
 if(!started){static int frame=0;if(++frame%120)return;P path=call(method(cls("UnityEngine","Application"),"get_persistentDataPath",0));std::string root=ascii(path);std::ifstream request(root+"/panel-audit.request");if(!request)return;output.open(root+"/panel-audit.jsonl",std::ios::trunc);if(!output){stopped=true;return;}P plant=il2cpp_object_new(cls("","Plant")),menu=il2cpp_object_new(cls("","PlantDataMenu"));if(!plant||!menu){output<<"{\"error\":\"allocation\"}\n";stopped=true;return;}ph=il2cpp_gchandle_new(plant,false);mh=il2cpp_gchandle_new(menu,false);setreffield(menu,"plant",plant);started=true;LOG("Panel audit started: %zu plant configurations",sizeof(panelCases)/sizeof(panelCases[0]));}
 P plant=il2cpp_gchandle_get_target(ph),menu=il2cpp_gchandle_get_target(mh);const auto& row=panelCases[at];
 setfield(plant,"thePlantType",row.id);setfield(plant,"attackDamage",profile==1?137:profile==2?0:row.damage);setfield(plant,"thePlantAttackInterval",profile==1?0.375f:profile==2?0.f:row.interval);setfield(plant,"thePlantProduceInterval",profile==1?12.5f:profile==2?0.f:row.produce);setfield(plant,"thePlantHealth",row.hp);setfield(plant,"thePlantMaxHealth",row.hp);
 setfield(plant,"theShieldHealth",profile==1?543:0);setfield(plant,"attributeCount",profile==1?7:0);setfield(plant,"shootingCurse",profile==1?3:0);setfield(plant,"attackSpeedAdder",profile==1?-0.25f:0.f);setfield(plant,"attributeCountdown",profile==1?3.14f:0.f);setfield(plant,"attributeSpeed",profile==1?1.25f:1.f);setfield(plant,"magnetCount",profile==1?9:0);setfield(plant,"currentLightLevel",profile==1?2:0);
 P exception=nullptr;P text=il2cpp_runtime_invoke(method(cls("","PlantDataMenu"),"GetPlantInfo",0),menu,nullptr,&exception);
 P nameArgs[]={const_cast<int*>(&row.id)};P title=call(overload(cls("","Lawnf"),"GetName",{"PlantType"}),nullptr,nameArgs);
 output<<"{\"id\":"<<row.id<<",\"profile\":"<<profile<<",\"exception\":"<<(exception?"true":"false")<<",\"raw\":"<<quote(utf8(text))<<",\"rendered\":"<<quote(rendered(text))<<",\"name\":"<<quote(utf8(translated(title)))<<"}\n";output.flush();
 if(exception){LOG("Panel audit managed exception at %d",row.id);stopped=true;}
 else if(++profile==3){profile=0;++at;}
 if(at==sizeof(panelCases)/sizeof(panelCases[0])||stopped){output<<"{\"complete\":"<<(stopped?"false":"true")<<",\"configurations\":"<<at<<"}\n";output.close();il2cpp_gchandle_free(ph);il2cpp_gchandle_free(mh);ph=mh=0;stopped=true;LOG("Panel audit finished: %zu",at);}
}
}
