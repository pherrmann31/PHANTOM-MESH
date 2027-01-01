"""Test actual LVGL sound dialog with simulated local sound/config bridge."""
from pathlib import Path
import tempfile, subprocess, sys
ui,lvgl,lib,output=map(lambda s:Path(s).resolve(),sys.argv[1:])
src=ui/'source/graphics/TFT/PhantomSound.cpp'
test=r'''
#include <array>
#include <cassert>
#include <cstdio>
#include "graphics/view/TFT/PhantomSoundProfile.h"
using namespace phantom::sound;
static Profile profile=migrate(Default);static uint32_t cfg=Default;static unsigned request=0;static bool isPreview=false,stopped=false,authorized=true,banner=true;
extern "C" uint32_t phantomSoundConfig(){return cfg;}
extern "C" bool phantomSoundSave(uint32_t c){if(!valid(c))return false;cfg=c;return true;}
extern "C" bool phantomSoundGetProfile(Profile *p){*p=profile;return true;}
extern "C" bool phantomSoundSetProfile(const Profile *p){if(!validProfile(*p))return false;profile=*p;cfg=legacy(profile);return true;}
extern "C" unsigned phantomSoundWavStatus(){return 0;}
extern "C" void phantomSoundRequest(unsigned e,bool preview){request=e;isPreview=preview;}
extern "C" void phantomSoundStop(){stopped=true;}
#include "SOURCE_PATH"
static std::array<uint16_t,320*240> buf{},frame{};
void flush(lv_display_t *d,const lv_area_t *a,uint8_t *p){
    auto *s=(uint16_t *)p;
    for(int y=a->y1;y<=a->y2;y++)for(int x=a->x1;x<=a->x2;x++)frame[y*320+x]=*s++;
    lv_display_flush_ready(d);
}
void snapshot(lv_display_t *d,const char *name){
    lv_obj_update_layout(phantom::panel);lv_refr_now(d);
    FILE *f=fopen(name,"wb");assert(f);fprintf(f,"P6\n320 240\n255\n");
    for(auto c:frame){fputc(((c>>11)&31)*255/31,f);fputc(((c>>5)&63)*255/63,f);fputc((c&31)*255/31,f);}fclose(f);
}
lv_obj_t* control(unsigned cmd){for(auto &entry:phantom::controls)if(entry.first==cmd)return entry.second;return nullptr;}
void click(unsigned cmd){assert(control(cmd));lv_obj_send_event(control(cmd),LV_EVENT_CLICKED,nullptr);}
int main(int argc,char **argv){
    lv_init();auto *d=lv_display_create(320,240);
    lv_display_set_color_format(d,LV_COLOR_FORMAT_RGB565);lv_display_set_buffers(d,buf.data(),nullptr,sizeof(buf),LV_DISPLAY_RENDER_MODE_FULL);lv_display_set_flush_cb(d,flush);
    lv_display_set_theme(d,lv_theme_default_init(d,lv_color_hex(0x176b0a),lv_color_hex(0x2cff05),true,&ui_font_montserrat_14));
    phantom::openSounds(false,[](){return authorized;},[](){return banner;},[](){banner=!banner;});assert(phantom::panel&&phantom::controls.size()==5);
    assert(phantom::controls.front().first==phantom::Back); click(phantom::Banner);assert(!banner);
    assert(!control(Emergency)&&!control(phantom::Override));snapshot(d,argv[1]);
    click(phantom::Volume);assert(volume(cfg)==5);click(phantom::Mute);assert(muted(cfg));click(phantom::Stop);assert(stopped);
    click(phantom::Back);assert(!phantom::panel);
    phantom::openSounds(true,[](){return authorized;},[](){return banner;},[](){banner=!banner;});assert(phantom::panel&&phantom::controls.size()==13);
    assert(!control(phantom::Banner));
    click(Emergency);assert(phantom::editing==Emergency);
    assert(control(phantom::NextTone)&&control(phantom::EventVolume));
    click(phantom::NextTone);assert(profile.choice[Emergency]==fallback(Emergency)+1);
    click(phantom::EventVolume);assert(profile.gain[Emergency]==1);
    for(unsigned i=profile.choice[Emergency];i<BuiltinCount;++i)click(phantom::NextTone);
    assert(profile.choice[Emergency]==BuiltinCount);
    click(phantom::Preview);assert(request==Emergency&&isPreview);
    click(phantom::Back);assert(phantom::editing==None&&phantom::panel);
    click(Emergency);assert(profile.choice[Emergency]==BuiltinCount);
    click(phantom::ResetEvent);assert(profile.choice[Emergency]==fallback(Emergency)&&!profile.gain[Emergency]);
    click(phantom::Back);
    click(phantom::Override);assert(!overrideMute(cfg));
    lv_obj_update_layout(phantom::panel);lv_area_t before,after;lv_obj_get_coords(control(phantom::Back),&before);
    lv_obj_scroll_to_y(phantom::body,100,LV_ANIM_OFF);snapshot(d,argv[2]);
    lv_obj_get_coords(control(phantom::Back),&after);assert(before.y1==after.y1);
    authorized=false;lv_tick_inc(300);lv_timer_handler();assert(!phantom::panel);
    puts("PASS: user controls, admin-only patterns, preview, local stop, persisted model, authorization exit; LVGL LCD renders.");
}
'''.replace('SOURCE_PATH',str(src))
with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
    t=Path(temp);(t/'test.cpp').write_text(test)
    flags=['-DLV_CONF_SKIP','-DLV_LVGL_H_INCLUDE_SIMPLE','-I'+str(lvgl),'-I'+str(lvgl/'include/lvgl'),'-I'+str(lvgl/'include'),'-I'+str(ui/'include'),'-I'+str(ui/'generated/ui_320x240')]
    objs=[]
    for size in (14,16):
        obj=t/f'font{size}.o'
        subprocess.run(['gcc',*flags,'-c',str(ui/f'generated/ui_320x240/ui_font_montserrat_{size}.c'),'-o',str(obj)],check=True);objs.append(str(obj))
    subprocess.run(['g++','-std=c++17','-DT_DECK','-DARDUINO_ARCH_ESP32','-DVIEW_320x240',*flags,str(t/'test.cpp'),*objs,str(lib),'-lm','-o',str(t/'test')],check=True)
    subprocess.run([str(t/'test'),str(output/'sound-user.ppm'),str(output/'sound-admin.ppm')],check=True)
