"""Exercise the actual expiry, kick and post-teleport dispatch paths without a realm."""
from pathlib import Path
import subprocess,sys,tempfile
root=Path(sys.argv[1])/'src/game'
def fragment(file,marker):
    text=(root/file).read_text(encoding='utf-8-sig')
    i=text.index(marker)
    return text[i:text.index('\n}',i)+2]
expire=fragment('Battlefield/Battlefield.cpp','void Battlefield::UpdateBattlefieldPlayers()')
kick=fragment('Battlefield/BattlefieldWG.cpp','void BattlefieldWG::KickBattlefieldPlayer(Player* player)')
effect=fragment('Spells/SpellEffects.cpp','    // Spell 53360 can transfer')
assert 'sObjectMgr' not in expire and 'scriptMap->ScriptsStart' in effect
code=r'''
#include <map>
#include <ctime>
#include <cassert>
#include <vector>
#include <functional>
using ObjectGuid=int;
struct Player;
struct Ref {Player* p; Player* getSource() const{return p;}};
struct Map {
    std::vector<Ref> list;
    std::vector<Ref> const& GetPlayers(){return list;}
    int starts=0;
    template<class... T> void ScriptsStart(T...){++starts;}
};
struct Obj {Map* m=nullptr;bool person=true;bool IsPlayer(){return person;} Map* GetMap(){assert(m);return m;}};
struct Player:Obj {
    int guid=1,zone=4197,casts=0;
    bool world=true,transfer=false;
    std::function<void()> callback;
    int GetObjectGuid(){return guid;} bool IsInWorld(){return world;}
    bool IsBeingTeleported(){return transfer;} bool IsBeingTeleportedFar(){return transfer;}
    int GetCachedZoneId(){return zone;}
    Player& GetMapRef(){return *this;}Map* getTarget(){return m;}
    void CastSpell(Player*,int id,int){assert(id==53360);++casts;if(callback)callback();}
};
enum {SPELL_TELEPORT_DALARAN=53360,TRIGGERED_OLD_TRIGGERED=1,SCRIPT_TYPE_SPELL=2,TARGET_TYPE_UNIT=3,TARGET_TYPE_UNIT_DEST,TARGET_TYPE_GAMEOBJECT,TARGET_TYPE_LOCK};
struct BattlefieldPlayer {time_t removeTime=1;unsigned removeDelay=0;};
struct Battlefield {
    Map m_map;
    std::map<int,BattlefieldPlayer*> m_activePlayers;
    std::map<int,bool> m_zonePlayers;
    int removed=0,updates=0,m_zoneId=4197;
    bool HasPlayer(int){return true;}void RemovePlayerFromRaid(int){++removed;}
    void OnBattlefieldPlayersUpdate(){++updates;}
    virtual void KickBattlefieldPlayer(Player*)=0;
    void UpdateBattlefieldPlayers();
};
struct BattlefieldWG:Battlefield {void KickBattlefieldPlayer(Player*) override;};
#define DEBUG_FILTER_LOG(...)
''' + expire + '\n' + kick + r'''
void dispatch(Obj* m_trueCaster,int effectTargetType=TARGET_TYPE_UNIT){
    struct SpellInfo{unsigned Id=53360;} info,*m_spellInfo=&info;
    Obj* unitTarget=m_trueCaster;Obj* gameObjTarget=m_trueCaster;
''' + effect + r'''
int main(){
    for(int mode=0;mode<=8;mode++){
        BattlefieldWG b;Player p;Map other;
        p.m=&b.m_map;
        b.m_activePlayers[1]=new BattlefieldPlayer;
        b.m_zonePlayers[1]=true;
        b.m_map.list.push_back({&p});
        switch(mode){
            case 1:p.m=&other;break;
            case 2:p.m=nullptr;break;
            case 3:p.world=false;break;
            case 4:p.transfer=true;break;
            case 5:p.zone=1;break;
            case 6:b.m_zonePlayers.clear();break;
            case 7:b.m_map.list.clear();break;
            case 8:b.m_zonePlayers[1]=false;break;
        }
        p.callback=[&](){
            assert(b.m_activePlayers.empty());
            b.UpdateBattlefieldPlayers();
            p.m=nullptr;dispatch(&p);
        };
        b.UpdateBattlefieldPlayers();
        b.UpdateBattlefieldPlayers();
        assert(p.casts==(mode==0?1:0));assert(b.removed==1&&b.updates==1);
        assert(b.m_activePlayers.empty()&&b.m_map.starts==0&&other.starts==0);
    }
    BattlefieldWG b;Player p;p.m=&b.m_map;
    b.m_activePlayers[1]=new BattlefieldPlayer;b.m_activePlayers[1]->removeTime=0;
    b.UpdateBattlefieldPlayers();assert(b.removed==0);delete b.m_activePlayers[1];
    dispatch(&p);dispatch(&p,TARGET_TYPE_GAMEOBJECT);assert(b.m_map.starts==2);
    p.transfer=true;dispatch(&p);p.transfer=false;p.world=false;dispatch(&p);assert(b.m_map.starts==2);
    Obj npc;npc.person=false;npc.m=&b.m_map;dispatch(&npc);assert(b.m_map.starts==3);
}
'''
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    (p/'exit.cpp').write_text(code)
    subprocess.run(['cl','/nologo','/std:c++20','/EHsc','exit.cpp','/Fe:wg.exe'],check=True,cwd=p)
    subprocess.run([str(p/'wg.exe')],cwd=p,timeout=10,check=True)
print('Wintergrasp expiry, map ownership, reentrant removal and detached script effects passed')
