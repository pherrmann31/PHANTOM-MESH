#include "graphics/view/TFT/PhantomSound.h"
#include <cassert>
#include <cstdio>
using namespace phantom::sound;
int main(){
    auto kind=[](const char *s,bool family){return classify((const uint8_t*)s,strlen(s),family);};
    assert(kind("Hallo",true)==Message&&kind("[NOTFALL] Hilfe",false)==Message);
    assert(kind("[NOTFALL] Hilfe",true)==Emergency&&kind("[ALARM] Text",true)==Alarm);
    assert(kind("[HILFE] Text",true)==Help&&kind("[TEST] ÜBUNG",true)==Test);
    assert(kind("[STATUS] Alles OK.",true)==Okay&&kind("[ACK:1234]",true)==None&&kind("[TACK:1234]",true)==None);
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
    puts("PASS: seven distinct events, family channel isolation, mute override, preview/critical priority and settings validation.");
}
