#undef NDEBUG
#include "graphics/view/TFT/PhantomFamilySettings.h"
#include <cassert>
#include <cstring>
#include <string>
#include <cstdio>
int main() {
    using F=phantom::FamilySettings;
    F f; assert(f.valid()); assert(!f.enabled(F::AlarmText)); assert(!f.enabled(F::Extra1Text)); assert(!f.enabled(F::Extra2Text));
    assert(f.set(F::AlarmText,"Familienalarm TEST")); assert(f.enabled(F::AlarmText));
    assert(!f.set(F::AlarmText,"  ")); assert(!f.set(F::AlarmText,"a\nb"));
    assert(!f.set(F::AlarmText,std::string(121,'x').c_str()));
    assert(std::strcmp(f.alarm,"Familienalarm TEST")==0);
    assert(f.set(F::Extra1Name,"TREFFPUNKT")); assert(!f.enabled(F::Extra1Text));
    assert(f.set(F::Extra1Text,"Wir sind zuhause")); assert(f.enabled(F::Extra1Text));
    assert(f.set(F::Extra2Name,"STROM DA")); assert(f.set(F::Extra2Text,"Strom ist wieder da.")); assert(f.enabled(F::Extra2Text));
    assert(f.set(F::Extra2Name,"")); assert(!f.enabled(F::Extra2Text));
    assert(f.set(F::AlarmText,std::string(120,'x').c_str()));
    assert(f.valid()); F copied; std::memcpy(&copied,&f,sizeof(f));assert(copied.valid());
    std::memset(copied.alarm,'x',sizeof(copied.alarm)); assert(!copied.valid());
    copied=f;copied.version=2;assert(!copied.valid());
    assert(f.set(F::AlarmText,"")); assert(!f.enabled(F::AlarmText));
    puts("PASS: blank defaults, explicit activation, lengths, blank/deactivation, independent extra buttons, invalid stored records");
}
