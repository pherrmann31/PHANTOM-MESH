"""Render/test actual update presentation with LVGL and simulated checksum-verified offer.
No network, device flash or real update occurs.
Usage: python test_update_dialog.py <device-ui> <lvgl> <liblvgl.a> <preview.ppm>
"""
from pathlib import Path
import tempfile, subprocess, sys, re
ui,lvgl,lib,preview=map(lambda x:Path(x).resolve(),sys.argv[1:])
source=(ui/'source/graphics/TFT/PhantomUpdate.cpp').read_text()
current=re.search(r'PHANTOM_RELEASE_VERSION \"([^\"]+)\"',(ui/'source/graphics/TFT/PhantomReleaseConfig.h').read_text()).group(1)
major,minor,patch=map(int,current.split('.')); next_version=f'{major}.{minor}.{patch+1}'
# Extract only the tested functions, not the surrounding namespace or nearby
# firmware-only services. The canonical source formats top-level function
# closing braces at column zero; nested blocks are indented.
def function_body(signature):
    start=source.index(signature)
    end=re.search(r'^}\s*$',source[start:],re.M)
    if not end:
        raise ValueError(f'Cannot extract C++ function: {signature}')
    return source[start:start+end.start()+1]+'\n'

start=source.index('void setButtonText(')
helper=source[start:source.index('\n',start)]+'\n'
assert helper.rstrip().endswith('}') and 'void setButtonText(' in helper
tick=helper+function_body('void tick(lv_timer_t*) {')
open_code=function_body('void openUpdater(bool technical) {')
# Regression: 3.0.8 added the SD loader between tick and beginUpdater.
# The presentation test must never copy the loader or namespace closure.
assert 'phantomSoundLoadWav' not in tick+open_code
assert 'void beginUpdater(' not in tick+open_code

header=r'''
#include "lvgl.h"
#include "graphics/view/TFT/PhantomUpdatePolicy.h"
#include <cassert>
#include <cstdio>
#include <string>
#include <vector>
#include <mutex>
#include <array>
#include <atomic>
#include <functional>
using namespace phantom;
#define PHANTOM_RELEASE_VERSION "CURRENT_VERSION"
namespace sound { enum Event { Update }; }
void phantomSoundRequest(unsigned,bool){}
LV_FONT_DECLARE(ui_font_montserrat_14)
LV_FONT_DECLARE(ui_font_montserrat_16)
enum Source { Stable, SD };
enum Command { CheckStable, CheckSD, Install, Accept, Rollback, Close, AutoCheck, Diagnose };
struct Manifest { std::string version,channel; };
struct Candidate { Manifest m; Source source=Stable; bool valid=false; };
static bool online=true, testBootFlag=false, isUser=true, isHome=true, isAdmin=false, testNeedsAdmin=false;
static bool busy=false, keyPresent=true, initialCheckDone=true, wasOnline=false, adminPanel=false,pendingPromptShown=false,panelWasPending=false;
static std::mutex guard;
static std::string status,notifiedVersion;
static Candidate candidate,stableCandidate;
static lv_obj_t *panel=nullptr,*statusLabel=nullptr,*homeButton=nullptr;
static lv_group_t *updateGroup=nullptr;
static std::vector<std::pair<Command,lv_obj_t*>> buttons;
static std::vector<std::pair<lv_indev_t*,lv_group_t*>> previousGroups;
static uint32_t bootTick=0,lastAuto=0;
static unsigned attempts=0;
static std::function<bool()> homeAllowed=[](){return isHome;};
bool user(){return isUser;} bool admin(){return isAdmin;} bool pending(){return testBootFlag;} bool connected(){return online;}
void report(const std::string &s){status=s;} bool start(Command){return false;}
void dismiss(){if(panel)lv_obj_delete(panel);panel=nullptr;statusLabel=nullptr;buttons.clear();if(updateGroup)lv_group_delete(updateGroup);updateGroup=nullptr;}
void action(lv_event_t *e){if((Command)(uintptr_t)lv_event_get_user_data(e)==Close)dismiss();}
void openUpdater(bool technical);
'''
main=r'''
static std::array<uint16_t,320*240> buf{}, frame{};
void flush(lv_display_t *d,const lv_area_t *a,uint8_t *p){
    auto *s=(uint16_t *)p;
    for(int y=a->y1;y<=a->y2;y++)for(int x=a->x1;x<=a->x2;x++)frame[y*320+x]=*s++;
    lv_display_flush_ready(d);
}
int main(int argc,char **argv){
    lv_init(); auto *d=lv_display_create(320,240);
    lv_display_set_color_format(d,LV_COLOR_FORMAT_RGB565);
    lv_display_set_buffers(d,buf.data(),nullptr,sizeof(buf),LV_DISPLAY_RENDER_MODE_FULL);
    lv_display_set_flush_cb(d,flush);
    lv_display_set_theme(d,lv_theme_default_init(d,lv_color_hex(0x176b0a),lv_color_hex(0x2cff05),true,&ui_font_montserrat_14));
    homeButton=lv_button_create(lv_screen_active());lv_label_create(homeButton);
    stableCandidate={{"NEXT_VERSION","stable"},Stable,true};
    lv_tick_inc(11000);
    isHome=false;tick(nullptr);assert(!panel);
    isHome=true;isUser=false;tick(nullptr);assert(!panel);
    isUser=true;tick(nullptr);assert(panel);assert(buttons.size()==3);
    assert(buttons[0].first==Close&&buttons[1].first==Install&&buttons[2].first==CheckStable);
    assert(!lv_obj_has_state(buttons[1].second,LV_STATE_DISABLED));
    lv_obj_update_layout(panel);lv_refr_now(d);
    lv_area_t pa;lv_obj_get_coords(panel,&pa);
    for(auto &entry:buttons){
        lv_area_t a;lv_obj_get_coords(entry.second,&a);
        assert(a.x1>=pa.x1&&a.x2<=pa.x2&&a.y1>=pa.y1&&a.y2<=pa.y2);
    }
    FILE *f=fopen(argv[1],"wb");assert(f);fprintf(f,"P6\n320 240\n255\n");
    for(auto c:frame){fputc(((c>>11)&31)*255/31,f);fputc(((c>>5)&63)*255/63,f);fputc((c&31)*255/31,f);}fclose(f);
    dismiss();tick(nullptr);assert(!panel);assert(!lv_obj_is_hidden(homeButton));
    openUpdater(false);assert(panel);dismiss();
    testBootFlag=true;tick(nullptr);assert(panel);assert(buttons[0].first==Close&&buttons[1].first==Accept&&buttons[2].first==Rollback);
    testBootFlag=false;tick(nullptr);assert(!panel);
    puts("PASS: Update-Popup auf Home einmalig, keine Unterbrechung auf anderen Seiten oder bei Sperre, Später erhält Hinweis, Benutzer-Buttons passen aufs LCD, Bestätigungsdialog.");
}
'''
with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
    t=Path(tmp);(t/'test.cpp').write_text((header+tick+open_code+main).replace('CURRENT_VERSION',current).replace('NEXT_VERSION',next_version))
    flags=['-DLV_CONF_SKIP','-DLV_LVGL_H_INCLUDE_SIMPLE','-I'+str(lvgl),' -I'+str(lvgl/'include/lvgl'),'-I'+str(lvgl/'include'),'-I'+str(ui/'include')]
    flags=[s.strip() for s in flags]
    objs=[]
    for size in (14,16):
        obj=t/f'font{size}.o'
        subprocess.run(['gcc',*flags,'-c',str(ui/f'generated/ui_320x240/ui_font_montserrat_{size}.c'),'-o',str(obj)],check=True)
        objs.append(str(obj))
    subprocess.run(['g++','-std=c++17',*flags,str(t/'test.cpp'),*objs,str(lib),'-lm','-o',str(t/'test')],check=True)
    subprocess.run([str(t/'test'),str(preview)],check=True)
