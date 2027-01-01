#include "lvgl.h"
#include "graphics/view/TFT/Themes.h"
#include "graphics/view/TFT/PhantomDashboard.h"
#include "graphics/view/TFT/PhantomKeyboard.h"
#include <cstring>
#include "screens.h"
#include "ui.h"
#include "lv_i18n.h"
#include <array>
#include <set>
#include <cstdio>
#include <cstdlib>
#include <csignal>
#include <execinfo.h>
#include <unistd.h>
extern "C" void action_on_boot_screen_displayed(lv_event_t *) {}
constexpr int W=320,H=240;
alignas(16) std::array<unsigned char,5*1024*1024> pool{};
alignas(4) std::array<uint16_t,W*H> buf{}, frame{};
void flush(lv_display_t *d,const lv_area_t *a,uint8_t *p){auto *s=(uint16_t *)p;for(int y=a->y1;y<=a->y2;y++)for(int x=a->x1;x<=a->x2;x++)frame[y*W+x]=*s++;lv_display_flush_ready(d);}
int main(){std::signal(SIGSEGV,[](int){void* a[30];int n=backtrace(a,30);backtrace_symbols_fd(a,n,2);_exit(1);});fprintf(stderr,"init\n");lv_init();auto *d=lv_display_create(W,H);lv_display_set_color_format(d,LV_COLOR_FORMAT_RGB565);lv_display_set_buffers(d,buf.data(),nullptr,sizeof(buf),LV_DISPLAY_RENDER_MODE_FULL);lv_display_set_flush_cb(d,flush);
lv_group_set_default(lv_group_create());fprintf(stderr,"group ready\n");lv_i18n_init(lv_i18n_language_pack);lv_i18n_set_locale("de");ui_init_boot();fprintf(stderr,"boot ready\n");lv_display_set_theme(d,lv_theme_default_init(d,lv_color_hex(0x176b0a),lv_color_hex(0x2cff05),false,&ui_font_montserrat_14));ui_init();fprintf(stderr,"views ready\n");
lv_label_set_text_static(objects.meshtastic_label,"PHANTOM MESH");lv_obj_set_hidden(objects.meshtastic_image,true);lv_obj_set_x(objects.meshtastic_label,0);
Themes::set(Themes::eDark);Themes::initStyles();phantom::Dashboard dashboard;dashboard.create();dashboard.setAdminMode(false);fprintf(stderr,"theme ready\n");
lv_obj_set_style_bg_image_recolor(objects.home_button,lv_color_hex(0x2cff05),LV_PART_MAIN);lv_obj_set_style_bg_image_recolor_opa(objects.home_button,LV_OPA_COVER,LV_PART_MAIN);
// Offline placeholders are demonstration data, not measured radio status.
lv_label_set_text_static(objects.home_nodes_label,"0 Knoten online");lv_label_set_text_static(objects.home_mail_label,"Keine neuen Nachrichten");lv_label_set_text_static(objects.home_time_label,"--:--");lv_label_set_text_static(objects.home_lora_label,"LoRa / nicht verbunden");lv_label_set_text_static(objects.home_signal_label,"Kein Signal");lv_label_set_text_static(objects.home_signal_pct_label,"");
for(auto *button:{objects.home_mail_button,objects.home_nodes_button,objects.home_time_button})Themes::recolorButton(button,true);
for(auto *button:{objects.home_lora_button,objects.home_bell_button,objects.home_location_button,objects.home_wlan_button,objects.home_mqtt_button})Themes::recolorButton(button,false);
fprintf(stderr,"before render\n");lv_screen_load(objects.main_screen);lv_obj_update_layout(objects.main_screen);lv_refr_now(d);
auto save=[&](const char *name){for(int i=0;i<20;i++){lv_tick_inc(20);lv_timer_handler();}lv_obj_update_layout(objects.main_screen);lv_refr_now(d);FILE *f=fopen(name,"wb");if(!f)exit(1);fprintf(f,"P6\n%d %d\n255\n",W,H);for(auto c:frame){fputc(((c>>11)&31)*255/31,f);fputc(((c>>5)&63)*255/63,f);fputc((c&31)*255/31,f);}fclose(f);};
// Verify actual personalised header, fallback and bounded layout on the LCD.
if (strcmp(lv_label_get_text(objects.meshtastic_label), "Benutzer: Nicht benannt")) return 74;
dashboard.setHomeUser(nullptr,"PH"); lv_obj_update_layout(objects.main_screen);
if (strcmp(lv_label_get_text(objects.meshtastic_label),"Benutzer: PH")) return 75;
dashboard.setHomeUser("Philipp Herrmann","PH"); lv_obj_update_layout(objects.main_screen);
if (strcmp(lv_label_get_text(objects.meshtastic_label),"Benutzer: Philipp Herrmann")) return 76;
dashboard.setHomeUser("Äußerst langer Gerätename mit vielen Buchstaben","PH");
lv_obj_update_layout(objects.main_screen);
lv_area_t header,top; lv_obj_get_coords(objects.meshtastic_label,&header);lv_obj_get_coords(objects.top_panel,&top);
if(header.x1<top.x1||header.x2>top.x2||header.y1<top.y1||header.y2>top.y2)return 77;
dashboard.setHomeUser("Philipp Herrmann","PH");lv_obj_update_layout(objects.main_screen);
save("dashboard-preview/home_user.ppm");
puts("PASS: Home-Benutzername, Kurzname/Fallback, lange Unicode-Namen und Header-Grenzen.");
// Verify the original controls remain parented and every nav destination fits on-screen.
for(auto &card:dashboard.cards) { if(lv_obj_get_parent(card.button)!=card.panel || lv_obj_get_parent(card.label)!=card.panel) return 2; }
int visible=0;for(auto &n:dashboard.nav){if(lv_obj_is_hidden(n.button))continue;visible++;lv_area_t a;lv_obj_get_coords(n.button,&a);fprintf(stderr,"nav %d %d %d %d\n",a.x1,a.y1,a.x2,a.y2);if(a.y1<198||a.y2>=H||a.x1<0||a.x2>=W)return 3;}
if(visible!=6)return 12;
using A=phantom::Dashboard;
// Regression: the UI itself, not just keyboard input, must use visible UTF-8 umlauts.
if(strcmp(lv_label_get_text(lv_obj_get_child(dashboard.menuActions[A::Back],0)),"ZURÜCK")!=0 ||
   strcmp(lv_label_get_text(lv_obj_get_child(dashboard.familyCancel,0)),"ZURÜCK")!=0 ||
   strcmp(lv_label_get_text(lv_obj_get_child(dashboard.actions[A::Alarm],0)),"ALARM AUSLÖSEN")!=0 ||
   strcmp(lv_label_get_text(lv_obj_get_child(dashboard.overviewAck,0)),"ALARM BESTÄTIGEN")!=0 ||
   strcmp(lv_label_get_text(lv_obj_get_child(dashboard.adminActions[0],0)),"FUNK & KANÄLE")!=0) return 67;

std::set<lv_obj_t *> distinct;
for(const auto &row:dashboard.settingsRows) {
    if(!distinct.insert(row.button).second||lv_obj_get_parent(row.button)!=objects.tab_page_basic_settings)return 13;
    if(row.adminOnly&&!lv_obj_is_hidden(row.button))return 14;
}
if(!lv_obj_is_hidden(objects.tab_page_tools)||!lv_obj_is_hidden(lv_tabview_get_tab_bar(objects.controller_tab_view)))return 16;
auto verifyPage=[&](A::Page pg,bool admin) {
    for(const auto &row:dashboard.settingsRows) {
        const bool expected=row.page==pg&&(!row.adminOnly||admin)&&row.available&&!(admin&&pg==A::SetupPage)&&
            (row.button!=dashboard.menuActions[A::PinChange]||dashboard.pinProtection);
        if(lv_obj_is_hidden(row.button)==expected) {
            fprintf(stderr,"visibility failure page %d button %p expected %d\n",int(pg),row.button,expected);
            return false;
        }
    }
    for (uint32_t i=0;i<lv_obj_get_child_count(objects.tab_page_basic_settings);++i) {
        auto *child=lv_obj_get_child(objects.tab_page_basic_settings,i);
        if (lv_obj_is_hidden(child)) continue;
        if ((child==dashboard.menuActions[A::Back]||child==dashboard.settingsBackSpace) && pg!=A::SetupPage) continue;
        if (!distinct.count(child)) {
            fprintf(stderr,"Unregistered visible row on page %d\n",int(pg));
            return false;
        }
    }
    if (!lv_obj_is_hidden(objects.basic_settings_alert_button)) return false;
    return true;
};
for (bool admin : {false,true}) {
    dashboard.setAdminMode(admin);
    for (auto page : {A::SetupPage,A::DisplayPage,A::NotificationsPage,A::BluetoothPage,A::RadioPage,A::NetworkPage,A::MessagePage,A::NodesPage,A::SecurityPage,A::SystemPage,A::DiagnosticsPage,A::WifiPage}) {
        lv_obj_set_hidden(objects.basic_settings_alert_button,false); // reproduce legacy initialization leak
        dashboard.setSettingsPage(page);
        if (!verifyPage(dashboard.settingsPage,admin)) return 81;
    }
}
dashboard.setSettingsPage(A::MessagePage);
if(lv_obj_is_hidden(dashboard.menuActions[A::ChatChannels]) || lv_obj_is_hidden(dashboard.menuActions[A::MessageDiagnostics]) || lv_obj_is_hidden(dashboard.menuActions[A::BellMode]) || !lv_obj_is_hidden(dashboard.menuActions[A::TechnicalStatus])) return 82;
dashboard.setSettingsPage(A::NotificationsPage);
if(dashboard.menuActions[A::SoundSettings] || !lv_obj_is_hidden(dashboard.menuActions[A::BellMode])) return 83;
dashboard.setSettingsPage(A::NetworkPage);
if(lv_obj_is_hidden(dashboard.menuActions[A::OpenWifi])||!lv_obj_is_hidden(dashboard.menuActions[A::WifiToggle])||!lv_obj_is_hidden(objects.basic_settings_wifi_button))return 84;
dashboard.setSettingsPage(A::WifiPage);
if(lv_obj_is_hidden(dashboard.menuActions[A::WifiToggle])||lv_obj_is_hidden(objects.basic_settings_wifi_button)||!lv_obj_is_hidden(dashboard.menuActions[A::BluetoothToggle]))return 85;
if(lv_obj_has_flag(dashboard.familyChannel,LV_OBJ_FLAG_CLICKABLE))return 86;
dashboard.setAdminMode(false);
puts("PASS: all settings pages in both modes; leaked legacy ringtone forcibly hidden.");
if(!verifyPage(A::SetupPage,false))return 24;
if(dashboard.menuActions[A::UserReboot]||!lv_obj_is_hidden(objects.basic_settings_reboot_button))return 87;
std::vector<lv_obj_t*> setupVisible;
for(uint32_t i=0;i<lv_obj_get_child_count(objects.tab_page_basic_settings);++i){auto *child=lv_obj_get_child(objects.tab_page_basic_settings,i);if(!lv_obj_is_hidden(child))setupVisible.push_back(child);}
if(setupVisible!=std::vector<lv_obj_t*>{dashboard.adminButton,dashboard.menuActions[A::OpenDisplay],dashboard.menuActions[A::OpenNotifications],dashboard.menuActions[A::UserFirmwareUpdate],dashboard.menuActions[A::UserAbout]})return 88;
const A::AdminAction adminOrder[]={A::Lock,A::DeviceSection,A::NotificationsSection,A::RadioSection,A::NetworkSection,A::GpsSection,A::FamilySection,A::MessageSection,A::NodesSection,A::SecuritySection,A::SystemSection,A::DiagnosticsSection};
for(uint32_t i=0;i<A::AdminCount;i++)if(lv_obj_get_child(dashboard.adminPanel,i)!=dashboard.adminActions[adminOrder[i]])return 89;
puts("PASS: five Setup controls in agreed sequence, admin topic order, banner only in Messages, WLAN subpage, family channel status read-only.");
if (lv_obj_is_hidden(dashboard.menuActions[A::UserFirmwareUpdate]) || !lv_obj_is_hidden(dashboard.menuActions[A::FirmwareUpdate])) return 78;
if (!lv_obj_is_hidden(dashboard.homeUpdate)) return 79;
lv_obj_set_hidden(dashboard.homeUpdate,false);
lv_label_set_text(lv_obj_get_child(dashboard.homeUpdate,0),"UPDATE 3.0.1 VERFÜGBAR");
lv_obj_update_layout(objects.main_screen);
lv_area_t updateArea;lv_obj_get_coords(dashboard.homeUpdate,&updateArea);
if(updateArea.x1<0||updateArea.x2>=W||updateArea.y1<24||updateArea.y2>=198)return 80;
save("dashboard-preview/home_stable_update.ppm");
lv_obj_set_hidden(dashboard.homeUpdate,true);
lv_obj_update_layout(objects.main_screen);
puts("PASS: Update-Hinweis auf Home, normaler Menüpunkt sichtbar und technischer Menüpunkt im Benutzer-Modus verborgen.");

if(!lv_obj_is_hidden(dashboard.menuActions[A::BluetoothToggle]))return 65;
for(int i=0;i<3;i++){
    char name[48];snprintf(name,sizeof(name),"TREFFPUNKT %d / KARTE",i+1);
    if(strcmp(lv_label_get_text(lv_obj_get_child(dashboard.pointOpen[i],0)),name))return 67;
    snprintf(name,sizeof(name),"TREFFPUNKT %d / GPS SPEICHERN",i+1);
    if(strcmp(lv_label_get_text(lv_obj_get_child(dashboard.pointSave[i],0)),name))return 68;
}
if(!lv_obj_is_hidden(dashboard.menuActions[A::OpenBluetooth])||!lv_obj_is_hidden(dashboard.menuActions[A::BluetoothStart]))return 33;
dashboard.setSettingsPage(A::BluetoothPage);
if(!verifyPage(A::SetupPage,false)||!lv_obj_is_hidden(dashboard.menuActions[A::BluetoothStart])||!lv_obj_is_hidden(dashboard.bluetoothNote))return 34;
dashboard.setSettingsPage(A::SetupPage);

dashboard.setSettingsPage(A::DisplayPage);if(!verifyPage(A::DisplayPage,false))return 25;
dashboard.setSettingsPage(A::NotificationsPage);if(!verifyPage(A::NotificationsPage,false))return 26;
dashboard.setSettingsPage(A::RadioPage);if(dashboard.settingsPage!=A::SetupPage)return 27;

int clicks=0; auto *original=dashboard.cards[0].button; auto *container=dashboard.cards[0].panel;
lv_obj_add_event_cb(original,[](lv_event_t *e){++*static_cast<int *>(lv_event_get_user_data(e));},LV_EVENT_CLICKED,&clicks);
lv_obj_send_event(container,LV_EVENT_CLICKED,nullptr); if(clicks!=1)return 4;
lv_obj_send_event(original,LV_EVENT_CLICKED,nullptr); if(clicks!=2)return 5;
if(!lv_obj_is_hidden(dashboard.actions[phantom::Dashboard::Send]) || !lv_obj_is_hidden(dashboard.actions[phantom::Dashboard::Cancel])) return 6;
// Hidden hardware capabilities retain their original semantics.
lv_obj_set_hidden(dashboard.cards[8].button,true);lv_obj_set_hidden(dashboard.cards[8].label,true);dashboard.refreshCards();if(!lv_obj_is_hidden(dashboard.cards[8].panel))return 7;
int visibleCards=0;for(size_t i=0;i<dashboard.cards.size();++i) if(!lv_obj_is_hidden(dashboard.cards[i].panel)) {
   if(i!=0&&i!=1&&i!=4&&i!=5)return 19; visibleCards++;
   lv_area_t a;lv_obj_get_coords(dashboard.cards[i].panel,&a);if(a.y2>=198)return 20;
}
if(visibleCards!=4)return 21;
lv_label_set_text_static(objects.home_mail_label,"2 neue\nNachrichten");
lv_label_set_text_static(objects.home_nodes_label,"3/5 Knoten\nonline");
lv_label_set_text_static(objects.home_location_label,"GPS wartet\nauf Fix");
lv_label_set_text_static(objects.home_time_label,"18:42:05\n30.12.2026");
save("dashboard-preview/home.ppm");
lv_obj_set_hidden(objects.home_panel,true);lv_obj_set_hidden(objects.top_panel,true);
lv_obj_set_hidden(objects.chats_panel,false);lv_obj_set_hidden(objects.top_chats_panel,false);
lv_label_set_text_static(dashboard.chatFamilyLabel,"Herrmann | Familienchat");
lv_label_set_text_static(objects.top_chats_label,"2 aktive Chats");
for(auto *name:{"Familie (Kanal 2)","Testknoten"}) {
  auto *b=lv_button_create(objects.chats_panel);lv_obj_set_size(b,LV_PCT(100),42);
  lv_obj_set_style_bg_color(b,lv_color_hex(0x111a14),LV_PART_MAIN);lv_obj_set_style_radius(b,9,LV_PART_MAIN);
  lv_obj_set_style_border_width(b,1,LV_PART_MAIN);lv_obj_set_style_border_color(b,lv_color_hex(0x29432c),LV_PART_MAIN);
  auto *l=lv_label_create(b);lv_label_set_text_fmt(l,LV_SYMBOL_ENVELOPE "   %s",name);lv_obj_set_style_text_font(l,&lv_font_montserrat_16,LV_PART_MAIN);lv_obj_align(l,LV_ALIGN_LEFT_MID,4,0);
}
dashboard.refreshTheme(objects.messages_button);save("dashboard-preview/chat.ppm");
lv_obj_set_hidden(objects.chats_panel,true);lv_obj_set_hidden(objects.top_chats_panel,true);
lv_obj_set_hidden(objects.home_panel,true);lv_obj_set_hidden(objects.top_panel,true);
lv_obj_set_hidden(objects.controller_panel,false);lv_obj_set_hidden(objects.top_settings_panel,false);
dashboard.refreshTheme(objects.settings_button);save("dashboard-preview/setup.ppm");
lv_area_t bt;if(!lv_obj_is_hidden(dashboard.menuActions[A::OpenBluetooth]))return 35;
lv_area_t ab;lv_obj_get_coords(dashboard.adminButton,&ab);if(ab.y2>=198)return 36;
dashboard.setSettingsPage(A::BluetoothPage);save("dashboard-preview/bluetooth_setup.ppm");
if(!lv_obj_is_hidden(dashboard.menuActions[A::BluetoothStart]))return 37;

dashboard.setSettingsPage(A::DisplayPage);save("dashboard-preview/display.ppm");
// LCD tone dialog is exercised separately in test_sound_dialog.py; it opens directly.
dashboard.setSettingsPage(A::SetupPage);
lv_obj_set_hidden(objects.controller_panel,true);lv_obj_set_hidden(objects.top_settings_panel,true);
lv_obj_set_hidden(dashboard.pinPanel,false);lv_obj_set_hidden(dashboard.pinTop,false);
dashboard.showPin("6-stellige PIN festlegen",3);save("dashboard-preview/pin.ppm");
lv_area_t keypad;lv_obj_get_coords(dashboard.pinKeys,&keypad);if(keypad.y2>=198)return 15;
lv_obj_set_hidden(dashboard.pinPanel,true);lv_obj_set_hidden(dashboard.pinTop,true);
dashboard.setAdminMode(true);if(lv_obj_is_hidden(dashboard.adminSos)||lv_obj_is_hidden(dashboard.mapDiagnostics))return 70;dashboard.setPinProtection(false);dashboard.setSettingsPage(A::SecurityPage);
if(!lv_obj_is_hidden(dashboard.menuActions[A::PinChange]))return 22;
dashboard.setPinProtection(true);if(lv_obj_is_hidden(dashboard.menuActions[A::PinChange]))return 23;
dashboard.setPinProtection(false);
lv_obj_set_hidden(dashboard.adminPanel,false);lv_obj_set_hidden(dashboard.adminTop,false);save("dashboard-preview/admin.ppm");
for(auto *button:dashboard.adminActions) {
    lv_area_t a;lv_obj_get_coords(button,&a);
    if(a.x1<0||a.x2>=W||a.y1<24)return 28;
}
lv_obj_set_hidden(dashboard.adminPanel,true);lv_obj_set_hidden(dashboard.adminTop,true);
lv_obj_set_hidden(objects.controller_panel,false);lv_obj_set_hidden(objects.top_settings_panel,false);
dashboard.setMenuText(A::RadioTx,"FUNK SENDEN: AN");
dashboard.setMenuText(A::WifiToggle,"WLAN: AN (Neustart)");
dashboard.setMenuText(A::BluetoothToggle,"BLUETOOTH: AUS (Neustart)");
dashboard.setMenuText(A::MqttToggle,"MQTT: AUS (Neustart)");
dashboard.setMenuText(A::FtpToggle,"DATEITRANSFER / FTP: AUS");
dashboard.setMenuText(A::MemoryToggle,"RAM-ANZEIGE: AUS");
struct PageRender {A::Page page;const char *name;};
for(auto entry:{PageRender{A::MessagePage,"message_settings"},PageRender{A::RadioPage,"radio"},PageRender{A::NetworkPage,"network"},PageRender{A::WifiPage,"wifi"},PageRender{A::DisplayPage,"device"},PageRender{A::SecurityPage,"security"},PageRender{A::NodesPage,"nodes_settings"},PageRender{A::SystemPage,"system"},PageRender{A::DiagnosticsPage,"diagnostics"}}) {
    dashboard.setSettingsPage(entry.page);
    if(!verifyPage(entry.page,true))return 29;
    char path[100];snprintf(path,sizeof(path),"dashboard-preview/%s.ppm",entry.name);save(path);
}
dashboard.setSettingsPage(A::RadioPage);
{lv_font_glyph_dsc_t glyph;const auto *f=lv_obj_get_style_text_font(objects.top_basic_settings_label,LV_PART_MAIN);
 if(strcmp(lv_label_get_text(objects.top_basic_settings_label),"FUNK & KANÄLE")!=0 || !lv_font_get_glyph_dsc(f,&glyph,0xC4,0)||glyph.is_placeholder)return 68;}
if(lv_obj_is_hidden(objects.basic_settings_channel_button)||lv_obj_is_hidden(objects.basic_settings_region_button)||!lv_obj_is_hidden(objects.basic_settings_wifi_button))return 30;
dashboard.setSettingsPage(A::DiagnosticsPage);
lv_obj_update_layout(objects.main_screen);lv_area_t backBefore,backAfter;
lv_obj_get_coords(dashboard.menuActions[A::Back],&backBefore);
lv_obj_scroll_to_y(objects.tab_page_basic_settings,180,LV_ANIM_OFF);lv_obj_update_layout(objects.main_screen);
lv_obj_get_coords(dashboard.menuActions[A::Back],&backAfter);
if(backBefore.y1!=backAfter.y1||backAfter.y1<24||backAfter.y2>=198)return 90;
lv_obj_scroll_to_y(objects.tab_page_basic_settings,0,LV_ANIM_OFF);
puts("PASS: Zurück im Admin-Menü bleibt beim Scrollen oben.");
if(lv_obj_is_hidden(objects.tools_mesh_detector_button)||!lv_obj_is_hidden(objects.basic_settings_channel_button))return 31;
lv_obj_set_hidden(objects.controller_panel,true);lv_obj_set_hidden(objects.top_settings_panel,true);
lv_obj_set_hidden(dashboard.offlinePanel,false);lv_obj_set_hidden(dashboard.offlineTop,false);
dashboard.setOfflineStatus("SD-Karte erkannt | 1 Kartenstil",true);lv_label_set_text_static(lv_obj_get_child(dashboard.offlineGps,0),"GPS: AN (Neustart)");save("dashboard-preview/offline.ppm");
lv_obj_set_hidden(dashboard.offlinePanel,true);lv_obj_set_hidden(dashboard.offlineTop,true);
dashboard.setAdminMode(false);if(!lv_obj_is_hidden(dashboard.adminSos)||!lv_obj_is_hidden(dashboard.mapDiagnostics))return 71;if(!lv_obj_is_hidden(objects.basic_settings_channel_button))return 17;
lv_obj_set_hidden(objects.home_panel,true);lv_obj_set_hidden(objects.top_panel,true);lv_obj_set_hidden(dashboard.emergencyPanel,false);lv_obj_set_hidden(dashboard.emergencyTop,false);dashboard.refreshTheme(dashboard.emergencyButton);
lv_label_set_text_static(dashboard.status,"Kanal 2: Herrmann | Schlüssel gesetzt");
lv_label_set_text_static(dashboard.preview,"Kein 112-Notruf.");
for(auto a:{phantom::Dashboard::Alarm,phantom::Dashboard::Extra1,phantom::Dashboard::Extra2}) lv_obj_set_state(dashboard.actions[a], LV_STATE_DISABLED, true);
dashboard.refreshTheme(dashboard.emergencyButton);
save("dashboard-preview/sos.ppm");
lv_obj_scroll_to_y(dashboard.emergencyPanel,150,LV_ANIM_OFF);save("dashboard-preview/sos_test.ppm");lv_obj_scroll_to_y(dashboard.emergencyPanel,0,LV_ANIM_OFF);
for(int i=0;i<phantom::Dashboard::Send;++i) {
    lv_area_t a;lv_obj_get_coords(dashboard.actions[i], &a);
    if(a.x1<0 || a.x2>=W) return 8;
}
for(auto a:{phantom::Dashboard::Alarm,phantom::Dashboard::Extra1,phantom::Dashboard::Extra2}) lv_obj_set_state(dashboard.actions[a], LV_STATE_DISABLED, false);
lv_label_set_text(lv_obj_get_child(dashboard.actions[phantom::Dashboard::Extra1],0),"TREFFPUNKT");
lv_label_set_text(lv_obj_get_child(dashboard.actions[phantom::Dashboard::Extra2],0),"STROM DA");
dashboard.refreshTheme(dashboard.emergencyButton);
save("dashboard-preview/sos_configured.ppm");
lv_obj_scroll_to_y(dashboard.emergencyPanel,500,LV_ANIM_OFF);save("dashboard-preview/sos_blackout.ppm");
lv_obj_scroll_to_y(dashboard.emergencyPanel,0,LV_ANIM_OFF);
dashboard.setEmergencyDraft(true,"[NOTFALL] Ich benoetige dringend Hilfe. Bitte Rueckmeldung.");lv_obj_update_layout(objects.main_screen);
save("dashboard-preview/sos_confirm.ppm");
for(auto a:{phantom::Dashboard::Send,phantom::Dashboard::Cancel}) {
  lv_area_t rect; lv_obj_get_coords(dashboard.actions[a],&rect);
  if(rect.y2>=198) return 11;
}
lv_obj_set_hidden(dashboard.emergencyPanel,true);lv_obj_set_hidden(dashboard.emergencyTop,true);
lv_obj_set_hidden(dashboard.familyPanel,false);lv_obj_set_hidden(dashboard.familyTop,false);
phantom::FamilySettings settings; if(!settings.set(phantom::FamilySettings::AlarmText,"Test: Familiennetz aktiv"))return 9;
dashboard.showFamilyList(settings);lv_label_set_text_static(dashboard.familyChannel,"Familienkanal: Herrmann | Funk & Kanäle");dashboard.refreshTheme(objects.settings_button);save("dashboard-preview/family.ppm");
lv_obj_scroll_to_y(dashboard.familyList,500,LV_ANIM_OFF);save("dashboard-preview/family_admin.ppm");
lv_obj_scroll_to_y(dashboard.familyList,0,LV_ANIM_OFF);
dashboard.showFamilyEditor(phantom::FamilySettings::AlarmText,settings);save("dashboard-preview/family_editor.ppm");
lv_area_t a, familyBackBefore, familyBackAfter;lv_obj_get_coords(dashboard.familyCancel,&familyBackBefore);
lv_obj_scroll_to_view(dashboard.familySave,LV_ANIM_OFF);lv_obj_update_layout(objects.main_screen);
lv_obj_get_coords(dashboard.familySave,&a);lv_obj_get_coords(dashboard.familyCancel,&familyBackAfter);
if(a.y2>=198||a.y1<24||familyBackBefore.y1!=familyBackAfter.y1)return 10;
// Exercise real LVGL keyboard events rather than merely testing that glyphs exist.
lv_obj_set_hidden(dashboard.familyPanel,true);lv_obj_set_hidden(dashboard.familyTop,true);
lv_obj_set_hidden(dashboard.overviewPanel,false);lv_obj_set_hidden(dashboard.overviewTop,false);
dashboard.refreshTheme(dashboard.emergencyButton);
lv_label_set_text(dashboard.overviewStatus,"! FAMILIENALARM !\nVon: Beispiel\n[ALARM] Dies ist ein Test.");
lv_obj_set_style_bg_color(dashboard.overviewStatus,lv_color_hex(0x2cff05),LV_PART_MAIN);lv_obj_set_style_bg_opa(dashboard.overviewStatus,LV_OPA_COVER,LV_PART_MAIN);
lv_obj_set_style_text_color(dashboard.overviewStatus,lv_color_black(),LV_PART_MAIN);
lv_label_set_text(dashboard.overviewMembers,"FAMILIE | NORMAL\n1 gelesen (explizit)\n\nBeispiel | Alles OK\nAkku 80% | zuletzt 3 min");
lv_label_set_text(lv_obj_get_child(dashboard.overviewAck,0),"GELESEN BESTÄTIGEN");
save("dashboard-preview/family_blackout.ppm");
lv_obj_scroll_to_y(dashboard.overviewPanel,500,LV_ANIM_OFF);save("dashboard-preview/family_points.ppm");
lv_obj_scroll_to_y(dashboard.overviewPanel,0,LV_ANIM_OFF);
lv_area_t overview;lv_obj_get_coords(dashboard.overviewPanel,&overview);if(overview.x1!=0||overview.y1!=24||overview.y2>=198)return 66;
lv_obj_set_hidden(dashboard.overviewPanel,true);lv_obj_set_hidden(dashboard.overviewTop,true);
lv_obj_set_hidden(objects.messages_panel,false);lv_obj_set_hidden(objects.top_messages_panel,false);
lv_obj_set_hidden(objects.keyboard,false);lv_keyboard_set_textarea(objects.keyboard,objects.message_input_area);
lv_textarea_set_text(objects.message_input_area,"");
auto pressKey=[&](const char *name){
    for(unsigned i=0;i<64;++i){
        const char *txt=lv_keyboard_get_button_text(objects.keyboard,i);
        if(txt&&strcmp(txt,name)==0){lv_buttonmatrix_set_selected_button(objects.keyboard,i);lv_obj_send_event(objects.keyboard,LV_EVENT_VALUE_CHANGED,nullptr);return true;}
    }
    return false;
};
lv_keyboard_set_mode(objects.keyboard,LV_KEYBOARD_MODE_TEXT_LOWER);
for(auto *key:{"ä","ö","ü","ß","ABC","Ä","Ö","Ü"})if(!pressKey(key))return 38;
if(strcmp(lv_textarea_get_text(objects.message_input_area),"äöüßÄÖÜ")!=0||strlen(lv_textarea_get_text(objects.message_input_area))!=14)return 39;
if(!pressKey(LV_SYMBOL_BACKSPACE)||strcmp(lv_textarea_get_text(objects.message_input_area),"äöüßÄÖ")!=0)return 40;
if(!pressKey("1#")||lv_keyboard_get_mode(objects.keyboard)!=LV_KEYBOARD_MODE_SPECIAL)return 41;
if(!pressKey("abc")||lv_keyboard_get_mode(objects.keyboard)!=LV_KEYBOARD_MODE_TEXT_LOWER)return 42;
for(uint32_t cp:{0xE4,0xF6,0xFC,0xDF,0xC4,0xD6,0xDC}){
    lv_font_glyph_dsc_t glyph;
    for (auto *font : {&ui_font_montserrat_12,&ui_font_montserrat_14,&ui_font_montserrat_16,&ui_font_montserrat_20}) {
        if(!lv_font_get_glyph_dsc(font,&glyph,cp,0)||glyph.is_placeholder)return 43;
    }
}
for(uint32_t cp:{0x2611,0x26A0,0x1F441,0x1F550}){
    lv_font_glyph_dsc_t glyph;
    if(!lv_font_get_glyph_dsc(&ui_font_montserrat_14,&glyph,cp,0)||glyph.is_placeholder)return 73;
}
puts("PASS: PHANTOM Chat-Status-Icons im echten 14px-Font.");
lv_textarea_set_text(objects.message_input_area,"Grüße aus Rottweil!");
lv_obj_set_size(objects.keyboard,320,112);lv_obj_align(objects.keyboard,LV_ALIGN_BOTTOM_MID,0,0);
lv_obj_set_pos(objects.messages_panel,0,-69);
save("dashboard-preview/german_keyboard.ppm");
lv_keyboard_set_mode(objects.keyboard,LV_KEYBOARD_MODE_TEXT_UPPER);save("dashboard-preview/german_keyboard_upper.ppm");
puts("PASS: real LVGL UTF-8 menu text, key input, lower/upper umlauts and non-placeholder glyphs at 12/14/16/20 px");
puts("Dashboard view and emergency panels rendered with LVGL (example data only)");return 0;}
