// Local diagnostic builds only. Logs the stock spawn path without altering it.
static thread_local int ghostDepth=0;
struct GhostScope { GhostScope(){++ghostDepth;} ~GhostScope(){--ghostDepth;} };
struct GhostV2 {float x,y;};
static void (*oldGhost)(P,int,int,int,M)=nullptr;
static P (*oldPlant)(P,int,int,int,P,GhostV2,bool,bool,P,M)=nullptr;
static void ghostDiagnostic(P self,int column,int row,int seed,M method){
    GhostScope scope;
    LOG("ABYSS ghost enter col=%d row=%d seed=%d",column,row,seed);
    oldGhost(self,column,row,seed,method);
    LOG("ABYSS ghost finished col=%d row=%d",column,row);
}
static P plantDiagnostic(P self,int column,int row,int seed,P target,GhostV2 position,bool freeSet,bool effect,P hit,M method){
    if(ghostDepth){
        P board=field<P>(self,"board"),abyss=stat("AbyssManager","_instance");
        LOG("ABYSS SetPlant seed=%d col=%d row=%d free=%d effect=%d board=%p abyss=%p limits=%d/%d/%d",seed,column,row,freeSet,effect,board,abyss,field<int>(abyss,"maxPlantCount"),field<int>(abyss,"superPlantCount"),field<int>(abyss,"ultiPlantCount"));
    }
    P result=oldPlant(self,column,row,seed,target,position,freeSet,effect,hit,method);
    if(ghostDepth)LOG("ABYSS SetPlant returned %p",result);
    return result;
}
static void initializeAbyssDiagnostics(){
    hook(cls("","CreatePlant"),"SetPlant",8,(P)plantDiagnostic,(P*)&oldPlant);
    hook(cls("","CreatePlant"),"SetGhostPlant",3,(P)ghostDiagnostic,(P*)&oldGhost);
}
