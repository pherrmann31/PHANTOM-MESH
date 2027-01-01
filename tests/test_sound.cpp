#include "graphics/view/TFT/PhantomSoundProfile.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
using namespace phantom::sound;
int main(){
    auto kind=[](const char *s,bool family){return classify((const uint8_t*)s,strlen(s),family);};
    assert(kind("Hallo",true)==Message&&kind("[NOTFALL] Hilfe",false)==Message);
    assert(kind("[NOTFALL] Hilfe",true)==Emergency&&kind("[ALARM] Text",true)==Alarm);
    assert(kind("[HILFE] Text",true)==Help&&kind("[TEST] ÜBUNG",true)==Test);
    assert(kind("[STATUS] Alles OK.",true)==Okay&&kind("[ACK:1234]",true)==None&&kind("[TACK:1234]",true)==None);
    assert(kind("[STATUS]",true)==Okay&&kind("[status] frei",true)==Okay&&kind("[Status]",true)==Okay);
    assert(kind("[hilfe]",true)==Help&&kind("[Notfall]",true)==Emergency&&kind("[alarm]",true)==Alarm&&kind("[test]",true)==Test);
    assert(kind("[STATUSX]",true)==Message&&kind("x[STATUS]",true)==Message&&kind("[STATUS]",false)==Message);
    assert(kind("[NOTFALL",true)==Message&&kind("",true)==Message);
    assert(valid(Default)&&volume(Default)==4&&!muted(Default)&&overrideMute(Default));
    assert(!valid(0)&&!valid(Default|1u<<30)&&!valid(Default|(3u<<6)));
    auto silent=Default|(1u<<4);
    assert(!allowed(silent,Message,false,false)&&!allowed(silent,Test,false,false)&&allowed(silent,Emergency,true,true)&&allowed(silent,Alarm,true,true));
    assert(!allowed(silent&~(1u<<5),Alarm,true,true));
    assert(!allowed(Default,Message,true,false)&&!allowed(Default,Help,false,true));
    assert(!allowed(Default|(2u<<(6+2*(Emergency-1))),Emergency,true,true));
    assert(!replace(Emergency,false,Message,false)&&!replace(Emergency,false,Emergency,true)&&!replace(Alarm,false,Help,false));
    assert(replace(Alarm,false,Emergency,false)&&replace(Message,false,Help,false));
    assert(!queueOver(Emergency,Emergency|256u)&&queueOver(Emergency|256u,Emergency)&&!queueOver(Emergency,Message));
    for(unsigned e=Message;e<=Last;++e){assert(strchr(tones[e].a,':')&&strchr(tones[e].b,':'));for(unsigned f=e+1;f<=Last;++f){assert(strcmp(tones[e].a,tones[f].a)!=0&&strcmp(tones[e].b,tones[f].b)!=0);}}
    auto old=Default|(1u<<6)|(2u<<(6+2*(Emergency-1)));
    auto p=migrate(old);assert(validProfile(p)&&legacy(p)==old);
    assert(p.choice[Message]==1&&p.choice[Emergency]==Off&&!profileAllowed(p,Emergency,false,false));
    p.choice[Emergency]=BuiltinCount;assert(profileAllowed(p,Emergency,true,true));
    p.gain[Emergency]=2;assert(eventGain(p,Emergency)>0.319f&&eventGain(p,Emergency)<0.321f);
    for(unsigned i=0;i<BuiltinCount;i++){assert(pattern(i)&&namesBuiltin[i]);for(unsigned j=0;j<i;j++)assert(strcmp(pattern(i),pattern(j))!=0);}
    assert(!pattern(BuiltinCount)&&wavChoice(20)&&wavChoice(29)&&!wavChoice(30));
    p.choice[Emergency]=31;assert(!validProfile(p));p.choice[Emergency]=20;p.gain[Emergency]=6;assert(!validProfile(p));
    uint8_t sample[46]={ 'R','I','F','F',38,0,0,0,'W','A','V','E','f','m','t',' ',16,0,0,0,1,0,1,0,128,62,0,0,0,125,0,0,2,0,16,0,'d','a','t','a',2,0,0,0,0,0};
    assert(validWav(sample,sizeof(sample)));assert(!validWav(sample,45));assert(!validWav(nullptr,46));
    for(unsigned i:{0u,4u,12u,20u,22u,24u,28u,32u,34u,36u,40u}){sample[i]^=1;assert(!validWav(sample,sizeof(sample)));sample[i]^=1;}
    puts("PASS: profile migration, all 20 distinct signals, 10 WAV slots, per-event gain, malformed WAV rejection.");
    puts("PASS: seven distinct events, family channel isolation, mute override, preview/critical priority and settings validation.");
}
