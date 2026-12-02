// 3.0.1 changed Board.iceRoads from an initialized array to a list populated
// later in startup. CheckBox indexes that list before the two scripted Abyss
// Ghost Glooms can spawn. SetPlant already permits free placement regardless of
// CheckBox's result, but evaluates CheckBox first and throws before that test.
// Scope the bypass to the stock Abyss GhostPlant helper and its two exact cells.
static thread_local P abyssGhostBoard=nullptr;
static void (*originalAbyssGhost)(P,P,M)=nullptr;
static bool (*originalCheckBox)(P,int,int,int,M)=nullptr;
struct AbyssGhostBoardScope {
    P previous;
    explicit AbyssGhostBoardScope(P board):previous(abyssGhostBoard){abyssGhostBoard=board;}
    ~AbyssGhostBoardScope(){abyssGhostBoard=previous;}
};
static void fixAbyssGhost(P self,P board,M method){
    // LTO leaves self unspecified on one original call site. Never inspect it.
    AbyssGhostBoardScope scope(board);
    originalAbyssGhost(self,board,method);
}
static bool checkAbyssGhostBox(P self,int column,int row,int seed,M method){
    if(abyssGhostBoard && seed==1070 && column==5 &&
       (row==1 || row==field<int>(abyssGhostBoard,"rowNum")-2) &&
       field<P>(self,"board")==abyssGhostBoard){
#ifdef PVZF301_DIAGNOSTICS
        LOG("ABYSS early ghost placement bypass col=%d row=%d seed=%d",column,row,seed);
#endif
        return true;
    }
    return originalCheckBox(self,column,row,seed,method);
}
static void initializeAbyssGhostFix(){
    hook(cls("","AbyssManager"),"GhostPlant",1,(P)fixAbyssGhost,(P*)&originalAbyssGhost);
    hook(cls("","CreatePlant"),"CheckBox",3,(P)checkAbyssGhostBox,(P*)&originalCheckBox);
}
