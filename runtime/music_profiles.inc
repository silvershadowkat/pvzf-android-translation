// Both profiles use the original game's DecompressOnLoad AudioClip behavior.
// No additional player, playback clock, polling or silent song. Only the current
// music sources and the game's explicitly preloaded roof pair retain decoded
// PCM; inactive profile data is unloaded on changes.
// Profile selection is fixed until restart. Only the three game music sources
// plus the two typed Parallel Adventure loop sources are redirected; sound
// effects and unknown/new tracks pass through unchanged.
static void (*oldSetMusicClip)(P,P,M)=nullptr;
static void (*oldProfilePlayMusic)(P,int,M)=nullptr;
static bool (*oldLoadMusicData)(P,M)=nullptr;
static P musicSources[3]={nullptr,nullptr,nullptr};
static uint32_t musicSourceHandles[3]={0,0,0};
#ifdef PVZF_GAME_42
static P parallelMusicSources[2]={nullptr,nullptr};
static uint32_t parallelMusicHandles[2]={0,0};
static void (*oldParallelPlayMusic)(P,int,P,M)=nullptr;
static void (*oldParallelPrepareLoop)(P,P,float,M)=nullptr;
static void (*oldParallelStopMusic)(P,M)=nullptr;
#endif
// Valid only inside the native Roof_pre call. Its own LoadAudioData calls
// should warm the selected roof stems, rather than unused factory stems.
static P preludeWarmOriginal[2]={nullptr,nullptr};
static P preludeWarmSelected[2]={nullptr,nullptr};
static P profileClip(P original,bool loadData=true);
static std::unordered_map<std::string,uint32_t> musicClipCache;
static uint32_t musicCleanup=0;
static bool musicCleanupNeeded=false;
static void trimProfileAudio(){
    P active[3]={nullptr,nullptr,nullptr};
    for(int i=0;i<3;++i)if(alive(musicSources[i]))
        active[i]=call(musicSources[i],"get_clip");
#ifdef PVZF_GAME_42
    P parallelActive[2]={nullptr,nullptr};
    for(int i=0;i<2;++i)if(alive(parallelMusicSources[i]))
        parallelActive[i]=call(parallelMusicSources[i],"get_clip");
#endif
    unsigned retired=0;
    for(auto it=musicClipCache.begin();it!=musicClipCache.end();){
        P clip=target(it->second);
        if(clip!=active[0]&&clip!=active[1]&&clip!=active[2]&&
#ifdef PVZF_GAME_42
           clip!=parallelActive[0]&&clip!=parallelActive[1]&&
#endif
           clip!=preludeWarmSelected[0]&&clip!=preludeWarmSelected[1]){
            il2cpp_gchandle_free(it->second);it=musicClipCache.erase(it);++retired;
        }else ++it;
    }
    if(retired){
        musicCleanupNeeded=true;
        LOG("Decoded music: released %u inactive references; %zu current clips",retired,musicClipCache.size());
    }
    // The per-clip unload API is stripped in official 4.1. Use its available
    // public asynchronous asset cleanup only after a real track retirement.
    // No cleanup on ordinary frames, no overlapping jobs, no broad file wipe.
    P pending=target(musicCleanup);
    if(pending&&!value<bool>(call(pending,"get_isDone")))return;
    release(musicCleanup);
    if(musicCleanupNeeded){
        P job=call(method(cls("UnityEngine","Resources"),"UnloadUnusedAssets",0));
        if(job)musicCleanup=il2cpp_gchandle_new(job,false);
        musicCleanupNeeded=false;
    }
}
static void profilePlayMusic(P o,int id,M m){
    P sources[]={stat("GameAPP","music"),stat("GameAPP","musicDrum"),
                 field<P>(stat("GameAPP","prelude"),"audioSource")};
    int i=0;
    for(P source:sources){
        if(source!=musicSources[i]){
            release(musicSourceHandles[i]);musicSources[i]=source;
            if(source)musicSourceHandles[i]=il2cpp_gchandle_new(source,false);
        }
        ++i;
    }
    preludeWarmSelected[0]=preludeWarmSelected[1]=nullptr;
    if(id==12){ // Official MusicType.Roof_pre, verified against 4.1 metadata.
        P musics=field<P>(stat("GameAPP","soundManager"),"musics");
        for(int j=0;j<2;++j){
            int stem=10+j;P args[]={&stem};
            preludeWarmOriginal[j]=call(musics,"get_Item",1,args);
        }
    }
    oldProfilePlayMusic(o,id,m);
    preludeWarmOriginal[0]=preludeWarmOriginal[1]=nullptr;
    trimProfileAudio();
}
static P profileClip(P original,bool loadData){
#ifdef PVZF_MUSIC_DIAGNOSTICS
    // Local diagnostic Original is a true factory-audio control group.
    if(!blooms)return original;
#endif
    std::string track=name(original);
    if(track.empty()||track.size()>64||!std::all_of(track.begin(),track.end(),[](unsigned char c){
        return (c>='A'&&c<='Z')||(c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_';
    }))return original;
    std::transform(track.begin(),track.end(),track.begin(),[](unsigned char c){return c>='A'&&c<='Z'?c+32:c;});
    std::string key=std::string(blooms?"blooms/":"original/")+track;
    auto found=musicClipCache.find(key);
    if(found!=musicClipCache.end()){
        P clip=target(found->second);
        if(alive(clip))return clip;
        // Scene cleanup may invalidate an asset. Reload the selected profile
        // instead of silently switching its next use to factory audio.
        il2cpp_gchandle_free(found->second);musicClipCache.erase(found);
    }
    if(musicClipCache.size()>=64)return original;
    P audio=cls("UnityEngine","AudioClip");
    M load=overload(cls("UnityEngine","Resources"),"Load",{"System.String","System.Type"});
    if(!audio||!load)return original;
    auto loadProfile=[&](const std::string& path){
        P args[]={str(path.c_str()),il2cpp_type_get_object(il2cpp_class_get_type(audio))};
        return call(load,nullptr,args);
    };
    P selected=loadProfile("englishmusic/"+key);
    // Tracks without a reviewed Blooms replacement keep the normalized original,
    // including new 4.1 boss music. Missing assets retain the official track.
    if(!alive(selected)&&blooms)selected=loadProfile("englishmusic/original/"+track);
    if(!alive(selected)){
        LOG("Music resource unavailable; retaining official clip: %s",key.c_str());
        return original;
    }else {
        LOG("Music decompressed resource loaded: %s",key.c_str());
        if(loadData){
            if(oldLoadMusicData)oldLoadMusicData(selected,nullptr);
            else call(selected,"LoadAudioData");
        }
    }
    musicClipCache[key]=il2cpp_gchandle_new(selected,false);
    return selected;
}
static bool loadMusicData(P clip,M m){
    // All unrelated preload calls take just two pointer comparisons.
    for(int i=0;i<2;++i)if(clip&&clip==preludeWarmOriginal[i]){
        P selected=profileClip(clip,false);
        preludeWarmSelected[i]=selected;
        return oldLoadMusicData(selected,m);
    }
    return oldLoadMusicData(clip,m);
}
static void setMusicClip(P source,P clip,M m){
    // SFX assignments take only pointer comparisons. No reflection, Unity API,
    // string inspection or resource lookup is added to their hot path.
    if(source&&(source==musicSources[0]||source==musicSources[1]||source==musicSources[2])&&alive(clip))
        clip=profileClip(clip);
    oldSetMusicClip(source,clip,m);
}

#ifdef PVZF_GAME_42
// Official 4.2 NewPVZ.AudioManager has its own music/drum pair. Register only
// those sources at a track transition, never discover AudioSources per frame.
static void parallelPlayMusic(P manager,int id,P board,M m){
    P sources[]={field<P>(manager,"music"),field<P>(manager,"music_drum")};
    for(int i=0;i<2;++i)if(sources[i]!=parallelMusicSources[i]){
        release(parallelMusicHandles[i]);parallelMusicSources[i]=sources[i];
        if(sources[i])parallelMusicHandles[i]=il2cpp_gchandle_new(sources[i],false);
    }
    oldParallelPlayMusic(manager,id,board,m);
    trimProfileAudio();
}
static void parallelPrepareLoop(P source,P clip,float startTime,M m){
    // Pass the selected clip into PrepareLoop itself: its frequency/sample
    // bounds and the later drum synchronization must use that same clip.
    // Swapping only set_clip would leave factory sample bounds in this method.
    // Current source assets: MainMenu starts at 1s; all others at 0s. Preserve
    // these offsets and the game's scheduling, pause, fade and volume logic.
    if(blooms&&source&&(source==parallelMusicSources[0]||source==parallelMusicSources[1])&&alive(clip)){
        const std::string track=name(clip);
        // Audited 4.2 loops only. Day and Day_drum replacements have identical
        // frame counts/rates. Unknown tracks (including loon) stay official.
        if(track=="Day"||track=="Day_drum"||track=="MainMenu"||
           track=="SelectCard"||track=="UltimateBattle")clip=profileClip(clip);
    }
    oldParallelPrepareLoop(source,clip,startTime,m);
}
static void parallelStopMusic(P manager,M m){
    oldParallelStopMusic(manager,m);
    // A stale manager must not unregister a newer manager's active pair.
    if(field<P>(manager,"music")==parallelMusicSources[0]){
        for(int i=0;i<2;++i){release(parallelMusicHandles[i]);parallelMusicSources[i]=nullptr;}
        trimProfileAudio();
    }
}
#endif

#ifdef PVZF_MUSIC_DIAGNOSTICS
// Local A/B measurement only. Not installed in normal builds.
static void (*oldAuditSetTime)(P,float,M)=nullptr;
static unsigned auditSeeks=0;
static long long auditSeekMicros=0,auditMaxSeekMicros=0;
static unsigned auditFrames=0,auditSlowFrames=0;
static long long auditMaxFrameMicros=0;
static void musicAuditFrame(){
    static auto last=std::chrono::steady_clock::now();auto now=std::chrono::steady_clock::now();
    auto us=std::chrono::duration_cast<std::chrono::microseconds>(now-last).count();last=now;
    ++auditFrames;if(us>50000)++auditSlowFrames;auditMaxFrameMicros=std::max(auditMaxFrameMicros,(long long)us);
}
static void auditSetTime(P source,float seconds,M m){
    if(source!=musicSources[0]&&source!=musicSources[1]&&source!=musicSources[2]){oldAuditSetTime(source,seconds,m);return;}
    auto begin=std::chrono::steady_clock::now();oldAuditSetTime(source,seconds,m);
    auto us=std::chrono::duration_cast<std::chrono::microseconds>(std::chrono::steady_clock::now()-begin).count();
    ++auditSeeks;auditSeekMicros+=us;auditMaxSeekMicros=std::max(auditMaxSeekMicros,(long long)us);
}
static void musicAuditTick(){
    static auto start=std::chrono::steady_clock::now();auto now=std::chrono::steady_clock::now();
    if(now-start<std::chrono::seconds(10))return;
    LOG("Audio audit 10s: seeks=%u total_us=%lld max_us=%lld",auditSeeks,auditSeekMicros,auditMaxSeekMicros);
    LOG("Frame audit 10s: frames=%u over50ms=%u max_us=%lld",auditFrames,auditSlowFrames,auditMaxFrameMicros);
    auditSeeks=0;auditSeekMicros=0;auditMaxSeekMicros=0;start=now;
    auditFrames=0;auditSlowFrames=0;auditMaxFrameMicros=0;
}
#endif
