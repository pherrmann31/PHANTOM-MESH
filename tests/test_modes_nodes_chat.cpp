#include "graphics/common/VisibleNodeIndex.h"
#include "graphics/common/ChatHistory.h"
#include <cassert>
#include <cstdio>
int main(){
 NodeStore s;s.upsertUnknown(1,0,90,0,false,false);s.upsertUnknown(2,0,100,0,false,false);s.upsertUnknown(3,0,1,0,false,false);s.upsertUnknown(4,0,95,0,false,false);
 VisibleNodeIndex i;NodeListFilter f;f.curTime=100;f.secsUntilOffline=20;f.offline=true;f.favorites[0]=3;f.favorites[1]=4;i.rebuild(s,f,1);
 assert(i.ids().size()==4&&i.ids()[0]==4&&i.ids()[1]==3&&i.ids()[2]==1); // old favorite above recent non-favorites
 f.favorites={};i.rebuild(s,f,1);assert(!i.contains(3)&&i.ids()[0]==1);
 ChatHistory chat; ChatHistory::Entry a;a.sent=true;a.requestId=0x22;a.group=true;chat.append(a,true);
 auto *e=chat.findSent(0x22);assert(e&&!e->readCount());assert(e->markRead(0x1234,100));assert(!e->markRead(0x1234,101));assert(e->markRead(0x2345,105));assert(e->readCount()==2&&e->readTime==105);
 ChatHistory::Entry in;in.messageId=0x22;in.node=0x1234;chat.append(in,true);assert(chat.findIncoming(0x22,0x1234)&&!chat.findIncoming(0x22,0x2345));
 assert(chat.findSent(0x22)->readCount()==2);chat.setStatus(0x22,LogMessage::eAcked);assert(chat.findSent(0x22)->status==LogMessage::eAcked);
 puts("PASS: pinned favorite order and filter bypass, incoming ID and sender isolation, no duplicate read receipts");
}
