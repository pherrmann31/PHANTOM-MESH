#include "graphics/view/TFT/PhantomFamilySettings.h"
#include <cassert>
#include <cstring>
#include <cstdio>
using F=phantom::FamilyNetwork;
int main(){
    F f;constexpr uint32_t self=0x12345678,peer=0x87654321;
    assert(f.statusOf("[STATUS] Alles OK.")==F::Okay);
    assert(f.statusOf("[status]")==F::Okay&&f.statusOf("[Status] frei")==F::Okay&&f.statusOf("[STATUSX]")==F::Unknown);
    assert(f.statusOf("[ALARM] test")==F::Alarm);
    assert(f.idOf("[NOTFALL] test [ID:DEADBEEF]")==0xDEADBEEF);
    assert(!f.idOf(" [ID:DEADBEEG]"));
    assert(!f.receive(peer,self,"[ALARM] Alt [ID:0ABCDEF1]",25,false));
    assert(!f.pending()); // history is never a live alarm
    assert(f.receive(peer,self,"[NOTFALL] Test [ID:DEADBEEF]",26,true));
    assert(f.pending()&&f.pending()->node==peer&&f.pending()->id==0xDEADBEEF);
    assert(!f.receive(peer,self,"[NOTFALL] Test [ID:DEADBEEF]",26,true));
    assert(f.receive(peer,self,"[HILFE] Test [ID:00000002]",27,true));
    f.pending()->done=true;assert(f.pending()&&f.pending()->id==2);
    f.sent=0xDEADBEEF;
    assert(!f.receive(peer,self,"[ACK:12345678:DEADBEEF]",28,true));
    assert(f.member(peer).confirmed==f.sent);
    auto &m=f.member(99);
    f.receive(99,self,"[ACK:00000001:DEADBEEF]",28,true);assert(!m.confirmed);
    f.receive(99,self,"[ACK:12345678:DEADBEEA]",28,true);assert(!m.confirmed);
    f.receive(99,self,"[ACK:12345678:DEADBEEF]",28,false);assert(!m.confirmed);
    f.receive(self,self,"[ALARM] eigenes",29,true);
    auto &own=f.member(self);assert(own.status==F::Unknown);
    F exercise;exercise.sent=0x12345678;exercise.sentTest=0x87654321;
    assert(!exercise.receive(peer,self,"[TEST] ÜBUNG [ID:87654321]",2,true));
    assert(exercise.pending()&&exercise.pending()->test&&exercise.member(peer).status==F::Unknown);
    assert(exercise.receive(peer,self,"[NOTFALL] Hilfe [ID:12345678]",3,true));assert(!exercise.pending()->test);
    exercise.receive(peer,self,"[TACK:12345678:87654321]",4,true);assert(exercise.member(peer).testConfirmed==exercise.sentTest&&!exercise.member(peer).confirmed);
    exercise.receive(peer,self,"[ACK:12345678:12345678]",5,true);assert(exercise.member(peer).confirmed==exercise.sent);
    uint32_t target=0,id=0;assert(phantom::ReadReceipt::parse("[READ:12345678:87654321]",target,id)&&target==self&&id==peer);
    assert(!phantom::ReadReceipt::parse("[READ:12345678:8765432Z]",target,id));
    puts("PASS: distinct test alarm, real-alarm precedence, separate test ACK, strict read receipt parser");
    phantom::BlackoutSettings b;assert(b.valid()&&!b.reserved[0]&&!b.points[0].valid());
    static_assert(sizeof(phantom::BlackoutSettings)==32);
    b.reserved[0]=1;assert(b.valid());b.clearLegacy();assert(!b.reserved[0]);
    b.points[0]={482917000,84916700};assert(b.valid()&&b.points[0].valid());
    b.points[1]={910000000,84916700};assert(!b.valid());
    puts("PASS: live alarm, history, deduplication, separate explicit ACK, invalid coordinates");
}
