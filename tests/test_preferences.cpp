#undef NDEBUG
#include "graphics/view/TFT/PhantomFamilySettings.h"
#include <Preferences.h>
#include <cassert>
#include <cstring>
#include <cstdio>
int main() {
    using F=phantom::FamilySettings;
    F empty; assert(!empty.load()); assert(empty.valid()); assert(!empty.enabled(F::AlarmText));
    F settings;
    assert(settings.set(F::AlarmText,"Test"));
    assert(settings.set(F::Extra1Name,"Treffpunkt"));
    assert(settings.set(F::Extra1Text,"Test 1"));
    assert(settings.save());
    F loaded; assert(loaded.load()); assert(std::strcmp(loaded.alarm,"Test")==0);
    assert(loaded.enabled(F::Extra1Text) && !loaded.enabled(F::Extra2Text));
    Preferences::fail=true; assert(!loaded.save()); assert(!loaded.load()); assert(!loaded.enabled(F::AlarmText));
    Preferences::fail=false; assert(loaded.load()); assert(loaded.set(F::AlarmText,"")); assert(loaded.save());
    F afterReset; assert(afterReset.load()); assert(!afterReset.enabled(F::AlarmText) && afterReset.enabled(F::Extra1Text));
    using A=phantom::AdminSettings;
    A admin;
    assert(!admin.load() && !admin.configured() && !admin.pinEnabled);
    assert(!admin.setPin("12345") && !admin.setPin("1234567") && !admin.setPin("A23456"));
    assert(admin.setPin("001234") && admin.verify("001234") && !admin.verify("001235"));
    admin.offlineOnly=1;
    admin.pinEnabled=1;
    assert(admin.save());
    A restored; assert(restored.load() && restored.verify("001234") && restored.offlineOnly==1 && restored.pinEnabled==1);
    restored.pinEnabled=0;assert(restored.save());
    A reopened;assert(reopened.load() && !reopened.pinEnabled && reopened.offlineOnly && reopened.verify("001234"));
    // v1 record migration (old padding may be nonzero): keep PIN and offline setting, disable protection.
    Preferences::adminRecord[0]=1;Preferences::adminRecord[9]=255;
    assert(reopened.load()&&!reopened.pinEnabled&&reopened.offlineOnly&&reopened.verify("001234"));
    reopened.pinEnabled=1;assert(reopened.save());
    assert(restored.load()&&restored.pinEnabled);
    // Current mode persisted with independent optional PIN.
    restored.mode=1;assert(restored.save());A mode;assert(mode.load()&&mode.mode==1&&mode.pinEnabled);
    Preferences::adminRecord[0]=2;Preferences::adminRecord[10]=233;assert(mode.load()&&mode.mode==0&&mode.pinEnabled);
    mode.mode=1;assert(mode.save());assert(restored.load()&&restored.mode==1);
    phantom::FavoriteSettings fav;assert(!fav.load()&&fav.valid());assert(fav.toggle(0x1234)&&fav.toggle(0x4321)&&fav.save());
    phantom::FavoriteSettings saved;assert(saved.load()&&saved.contains(0x1234)&&saved.contains(0x4321));assert(saved.toggle(0x1234)&&saved.save());assert(fav.load()&&!fav.contains(0x1234)&&fav.contains(0x4321));
    puts("PASS: persistent mode, v2 migration, independent favorite store");
    F unchanged; assert(unchanged.load() && unchanged.enabled(F::Extra1Text));
    Preferences::fail=true; assert(!restored.save() && !restored.load()); Preferences::fail=false;
    assert(restored.load() && restored.verify("001234"));
    Preferences::adminRecord[0]=42; assert(!restored.load() && !restored.configured());
    assert(unchanged.load());
    puts("PASS: admin PIN persistent on/off, v1 migration, independent preferences namespace, offline mode, invalid records");
    Preferences::record[0]=42; assert(!afterReset.load()); assert(!afterReset.enabled(F::Extra1Text));
    phantom::BlackoutSettings blackout;
    assert(!blackout.load());assert(!blackout.reserved[0]);
    blackout.points[0]={482917000,84916700};assert(blackout.save());
    Preferences::blackoutRecord[4]=1; // prior firmware stored Auto-Blackout here
    phantom::BlackoutSettings restoredBlackout;assert(restoredBlackout.load() && !restoredBlackout.reserved[0] && restoredBlackout.points[0].valid());
    assert(restoredBlackout.save() && Preferences::blackoutRecord[4]==0);
    Preferences::blackoutRecord[0]=42;assert(!restoredBlackout.load() && !restoredBlackout.reserved[0]);
    puts("PASS: legacy auto-Blackout removed, points preserved, invalid record");
    puts("PASS: mocked Preferences API roundtrip, disabled empty alarm, failure and invalid record handling");
}
