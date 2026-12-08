// Almanac-only initialization. Reuse the stock, cached LawnStrings name lookup
// and caption component; never touch CardUI, planting IDs, costs or unlocks.
static Tick originalAlmanacCardStart=nullptr;
static P createAlmanacCaption(P card){
    // Some stock fusion cards have no Cost child at all. Clone only the caption
    // of the standard almanac card, with no scene search or retained scene PPtr.
    static const char16_t path[]=u"UI/Almanac/AlmanacPlantCard";
    P pathString=il2cpp_string_new_utf16(path,sizeof(path)/sizeof(path[0])-1);
    P loadArgs[]={pathString};
    P prefab=call(overload(cls("UnityEngine","Resources"),"Load",{"System.String"}),nullptr,loadArgs);
    P cardType=type(cls("","AlmanacCard"));P componentArgs[]={cardType};
    P prefabCard=call(overload(cls("UnityEngine","GameObject"),"GetComponent",{"System.Type"}),prefab,componentArgs);
    P source=field<P>(prefabCard,"textMesh");
    if(!source)return nullptr;
    P templateObject=call(source,"get_gameObject"),parent=call(card,"get_transform");
    if(!templateObject||!parent)return nullptr;
    P cloneArgs[]={templateObject,parent};
    P clone=call(overload(cls("UnityEngine","Object"),"Instantiate",{"UnityEngine.Object","UnityEngine.Transform"}),nullptr,cloneArgs);
    if(!clone)return nullptr;
    P textArgs[]={type(cls("TMPro","TextMeshPro"))};
    P label=call(overload(cls("UnityEngine","GameObject"),"GetComponent",{"System.Type"}),clone,textArgs);
    if(label)setreffield(card,"textMesh",label);
    return label;
}
static void almanacCardStart(P card,M info){
    season1::PreviewScope preview;
    originalAlmanacCardStart(card,info);
    P label=field<P>(card,"textMesh");
    int seed=field<int>(card,"theSeedType");
    P args[]={&seed};
    P name=call(method(cls("","Lawnf"),"GetName",1),nullptr,args);
    if(!name||il2cpp_string_length(name)==0)return;
    std::u16string value(il2cpp_string_chars(name),il2cpp_string_length(name));
    if(value==u"未命名")return;
    if(!label)label=createAlmanacCaption(card);
    if(!label)return;
    P captionArgs[]={translated(name)};
    call(label,"set_text",1,captionArgs);
}
static void initializeAlmanacCardLabels(){
    P card=cls("","AlmanacCard");
    if(!fieldInfo(card,"textMesh")||!fieldInfo(card,"theSeedType")||
       !method(cls("","Lawnf"),"GetName",1)){
        LOG("Missing 3.0.1 almanac label schema; labels unchanged");return;
    }
    hook(card,"Start",0,(P)almanacCardStart,(P*)&originalAlmanacCardStart);
}
