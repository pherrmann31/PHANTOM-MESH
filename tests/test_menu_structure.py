"""Check the actual registered LCD menu inventory and compile its page policy with a fake LVGL adapter.
The real LVGL rendering test remains separately required (dashboard_layout).
Usage: python tests/test_menu_structure.py checkout/device-ui
"""
from pathlib import Path
import re,sys,subprocess,tempfile
ui=Path(sys.argv[1]); src=(ui/'source/graphics/TFT/PhantomDashboard.cpp').read_text(); header=(ui/'include/graphics/view/TFT/PhantomDashboard.h').read_text()
view=(ui/'source/graphics/TFT/TFTView_320x240.cpp').read_text()
sound=(ui/'source/graphics/TFT/PhantomSound.cpp').read_text(); update=(ui/'source/graphics/TFT/PhantomUpdate.cpp').read_text()
# Actual registry: Setup is exactly the five approved entries (legacy Bluetooth page is unreachable).
setup=re.findall(r'addRow\((adminButton),SetupPage,false\)|custom\((\w+),"[^"]*",SetupPage,false\)',src)
assert [a or b for a,b in setup]==['adminButton','OpenDisplay','OpenNotifications','UserFirmwareUpdate','UserAbout']
assert not re.search(r'custom\(UserReboot,',src)
assert 'native(objects.basic_settings_reboot_button,SystemPage,true)' in src
assert 'custom(BellMode,"NACHRICHTEN-BANNER",MessagePage,true)' in src
assert 'custom(OpenWifi,"WLAN",NetworkPage,true' in src and 'native(objects.basic_settings_wifi_button,WifiPage,true)' in src
assert 'custom(WifiToggle,"WLAN: --",WifiPage,true' in src
assert 'familyChannel=label(familyList,' in src and 'lv_obj_add_event_cb(phantomDashboard.familyChannel' not in view
assert 'offlineRefresh' not in src and 'offlineRefresh' not in view
assert len(re.findall(r'custom\(SdRescan,',src))==1 and 'custom(SdRescan,"SD-KARTE NEU EINLESEN",SystemPage,true' in src
assert 'custom(AdminAbout,"GERÄTEINFO",SystemPage,true' in src
assert 'if(action==A::OpenNotifications){openSoundSettings();return;}' in view and 'case A::NotificationsSection:openSoundSettings();break;' in view
assert 'if(action==A::UserReboot)' not in view and re.search(r'void TFTView_320x240::ui_event_reboot_button\(lv_event_t \*e\)\s*\{\s*if \(!THIS->adminUnlocked\) return;',view)
assert 'phantomDashboard.settingsPage==A::WifiPage)showSettingsPage(A::NetworkPage)' in view
order=re.search(r'const AdminAction order\[\]=\{(.*?)\};',src,re.S).group(1)
assert re.sub(r'\s','',order).split(',')==['Lock','DeviceSection','NotificationsSection','RadioSection','NetworkSection','GpsSection','FamilySection','MessageSection','NodesSection','SecuritySection','SystemSection','DiagnosticsSection']
assert 'LV_OBJ_FLAG_FLOATING' in src and 'lv_obj_move_foreground(menuActions[Back])' in src
assert sound.index('button(panel,Back,"ZURÜCK")')<sound.index('body=lv_obj_create(panel)') and 'controls.resize(1)' in sound
assert update.index('add(panel,Close,"ZURÜCK")')<update.index('add(body,Install,')
assert 'if(!adminMode&&bannerEnabled&&toggleBanner)button(body,Banner' in sound
# Compile the actual setSettingsPage() body, not a separately re-implemented version.
page=re.search(r'enum Page\s*\{.*?\};',header,re.S).group(0)
action=re.search(r'enum MenuAction\s*\{.*?\};',header,re.S).group(0)
body=src[src.index('void Dashboard::setSettingsPage('):src.index('void Dashboard::setMenuText(')]
stub=r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
struct lv_obj_t {bool hidden=false;std::vector<lv_obj_t*> children;const char *text="";lv_obj_t *parent=nullptr;};
static lv_obj_t list,tab,tabbar,tools,content,title,legacy,space,back,pin,mode,display,wifi,notice,radio;
struct {lv_obj_t *controller_tab_view=&tab,*tab_page_tools=&tools,*tab_page_basic_settings=&list,*top_basic_settings_label=&title;} objects;
constexpr int LV_ANIM_OFF=0, LV_DIR_NONE=0;
void lv_tabview_set_active(lv_obj_t*,int,int){}
lv_obj_t *lv_tabview_get_tab_bar(lv_obj_t*){return &tabbar;}
lv_obj_t *lv_tabview_get_content(lv_obj_t*){return &content;}
void lv_obj_set_hidden(lv_obj_t *b,bool v){assert(b);b->hidden=v;}
void lv_obj_set_scroll_dir(lv_obj_t*,int){}
uint32_t lv_obj_get_child_count(lv_obj_t *b){return b->children.size();}
lv_obj_t* lv_obj_get_child(lv_obj_t *b,uint32_t i){return b->children.at(i);}
void lv_obj_move_to_index(lv_obj_t *b,int i){auto &v=b->parent->children;v.erase(std::find(v.begin(),v.end(),b));v.insert(v.begin()+std::min<int>(i,v.size()),b);}
void lv_obj_move_foreground(lv_obj_t *b){lv_obj_move_to_index(b,b->parent->children.size()-1);}
void lv_label_set_text_static(lv_obj_t *b,const char *s){b->text=s;}
void lv_obj_scroll_to_y(lv_obj_t*,int,int){}
struct Dashboard {
'''+page+action+r'''
    struct SettingRow{lv_obj_t *button;lv_obj_t *capability;Page page;bool adminOnly,available;};
    std::array<lv_obj_t*,MenuCount> menuActions{};std::vector<SettingRow> settingsRows{};
    bool adminMode=false,pinProtection=false;Page settingsPage=SetupPage;lv_obj_t *settingsBackSpace=&space;
    void setSettingsPage(Page);
};
'''+body+r'''
int main(){Dashboard d; d.menuActions[Dashboard::Back]=&back;d.menuActions[Dashboard::PinChange]=&pin;
    list.children={&legacy,&space,&back,&pin,&mode,&display,&wifi,&notice,&radio};for(auto b:list.children)b->parent=&list;
    d.settingsRows={{&mode,nullptr,Dashboard::SetupPage,false,true},{&display,nullptr,Dashboard::DisplayPage,false,true},
                    {&pin,nullptr,Dashboard::SecurityPage,true,true},{&wifi,nullptr,Dashboard::WifiPage,true,true},
                    {&notice,nullptr,Dashboard::MessagePage,true,true},{&radio,nullptr,Dashboard::RadioPage,true,false}};
    for(bool admin:{false,true}){d.adminMode=admin;for(int page=0;page<Dashboard::PageCount;++page){
        legacy.hidden=false;d.setSettingsPage(Dashboard::Page(page));assert(legacy.hidden);
        assert(back.hidden==(d.settingsPage==Dashboard::SetupPage));assert(space.hidden==back.hidden);
        for(auto &r:d.settingsRows){bool expected=r.page==d.settingsPage&&(!r.adminOnly||admin)&&r.available&&!(admin&&d.settingsPage==Dashboard::SetupPage)&&(&pin!=r.button||d.pinProtection);assert(r.button->hidden!=expected);}
    }}
    d.adminMode=true;d.pinProtection=true;d.setSettingsPage(Dashboard::SecurityPage);assert(!pin.hidden);
    puts("PASS: tatsächliche C++-Seitenlogik mit simulierten LVGL-Objekten (Modus, Fähigkeiten, PIN, Alt-Eintrag, Rücknavigation).");
}
'''
with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
 p=Path(temp);(p/'menu.cpp').write_text(stub);subprocess.run(['g++','-std=c++17',str(p/'menu.cpp'),'-o',str(p/'menu')],check=True);subprocess.run([str(p/'menu')],check=True)
print('PASS: Menüinventar, eindeutige Zuständigkeit, Töne direkt, kein Benutzer-Neustart, Admin-Reihenfolge.')
