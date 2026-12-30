#include "graphics/view/TFT/PhantomUpdatePolicy.h"
#include <cassert>
#include <cstdio>
using namespace phantom::otaPolicy;
int main(){
    assert(canInstall(true,false,false,true,true,true));
    assert(!canInstall(true,false,false,true,false,false));
    assert(!canInstall(true,false,false,true,true,false));
    assert(!canInstall(true,false,false,true,false,true));
    assert(!canInstall(true,false,true,true,true,true));
    assert(canInstall(true,true,true,true,false,false));
    assert(!canInstall(false,true,true,true,true,true));
    assert(!canInstall(true,true,true,false,true,true));
    assert(canConfirm(true,false,false));
    assert(!canConfirm(true,false,true));
    assert(canConfirm(true,true,true));
    assert(!canConfirm(false,true,false));
    assert(shouldCheck(false,false,false,true,true,true,false,0,10000,0,true));
    assert(!shouldCheck(false,false,false,true,true,true,false,0,9999,0,true));
    assert(!shouldCheck(false,false,false,false,true,true,false,0,10000,0,true));
    assert(!shouldCheck(false,false,false,true,true,false,false,0,10000,0,true));
    assert(!shouldCheck(false,false,false,true,false,true,false,0,10000,0,true));
    assert(!shouldCheck(false,false,true,true,true,true,false,0,10000,0,true));
    assert(!shouldCheck(true,false,false,true,true,true,false,0,10000,0,true));
    assert(!shouldCheck(false,true,false,true,true,true,false,0,10000,0,true));
    assert(!shouldCheck(false,false,false,true,true,true,true,0,10000,0,true));
    assert(!shouldCheck(false,false,false,true,true,true,false,3,10000,0,true));
    assert(!shouldCheck(false,false,false,true,true,true,false,1,10000,299999,false));
    assert(shouldCheck(false,false,false,true,true,true,false,1,310000,300000,false));
    puts("PASS: Stable-Installation für Benutzer, Beta/SD/Admin-Sperre, Teststart-Rechte und automatische Prüfung mit Zeitlimit");
}
