#include "graphics/view/TFT/PhantomBrand.h"
#include "fonts.h"
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#define CHECK(expr) do { if (!(expr)) { std::fprintf(stderr, "FAILED line %d: %s\n", __LINE__, #expr); return EXIT_FAILURE; } } while (0)

namespace
{
constexpr int WIDTH = 320, HEIGHT = 240;
alignas(4) std::array<uint16_t, WIDTH * HEIGHT> drawBuffer{}, framebuffer{};
void flush(lv_display_t *display, const lv_area_t *area, uint8_t *pixels)
{
    const auto *src = reinterpret_cast<const uint16_t *>(pixels);
    for (int y = area->y1; y <= area->y2; ++y)
        for (int x = area->x1; x <= area->x2; ++x)
            framebuffer[y * WIDTH + x] = *src++;
    lv_display_flush_ready(display);
}
void ppm(const char *path)
{
    FILE *f = std::fopen(path, "wb");
    if (!f) std::abort();
    std::fprintf(f, "P6\n%d %d\n255\n", WIDTH, HEIGHT);
    for (uint16_t c : framebuffer) {
        std::fputc(((c >> 11) & 31) * 255 / 31, f);
        std::fputc(((c >> 5) & 63) * 255 / 63, f);
        std::fputc((c & 31) * 255 / 31, f);
    }
    std::fclose(f);
}
}

int main()
{
    lv_init();
    auto *display = lv_display_create(WIDTH, HEIGHT);
    lv_display_set_color_format(display, LV_COLOR_FORMAT_RGB565);
    lv_display_set_buffers(display, drawBuffer.data(), nullptr, sizeof(drawBuffer), LV_DISPLAY_RENDER_MODE_FULL);
    lv_display_set_flush_cb(display, flush);
    auto *screen = lv_obj_create(nullptr);
    lv_obj_set_size(screen, WIDTH, HEIGHT);
    lv_obj_set_scrollable(screen, false);
    auto *arc = lv_arc_create(screen);
    lv_obj_set_size(arc, 140, 140);
    lv_obj_align(arc, LV_ALIGN_CENTER, 1, -19);
    lv_obj_set_hidden(arc, true);
    auto *button = lv_button_create(screen);
    lv_obj_align(button, LV_ALIGN_CENTER, 0, -24);
    lv_obj_set_style_bg_opa(button, LV_OPA_TRANSP, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(button, 0, LV_PART_MAIN);
    auto *edition = lv_label_create(screen);
    lv_obj_align(edition, LV_ALIGN_BOTTOM_MID, 0, -36);
    auto *version = lv_label_create(screen);
    lv_obj_set_style_text_font(version, &ui_font_montserrat_14, LV_PART_MAIN);
    lv_obj_align(version, LV_ALIGN_BOTTOM_MID, 0, -15);
    lv_label_set_text_static(version, "2.8.4.518d1da");
    auto *logo = lv_image_create(screen);
    lv_obj_align(logo, LV_ALIGN_CENTER, 0, -24);
    phantom::styleBoot(screen, logo, button, arc, edition, version, true);
    lv_screen_load(screen);
    lv_obj_update_layout(screen);
    CHECK(std::strcmp(lv_label_get_text(edition), "PHILIPP HERRMANN EDITION") == 0);
    CHECK(std::strcmp(lv_label_get_text(version), "2.8.4.518d1da") == 0);
    CHECK(lv_obj_get_width(logo) == 284 && lv_obj_get_height(logo) == 112);
    CHECK(lv_obj_get_width(button) == 210 && lv_obj_get_height(button) == 112);
    CHECK(lv_obj_get_child_count(logo) == 1);
    auto *scan = lv_obj_get_child(logo, 0);
    CHECK(!lv_obj_has_flag(scan, LV_OBJ_FLAG_CLICKABLE));
    for (int i = 0; i < 10; ++i) { lv_tick_inc(20); lv_timer_handler(); }
    lv_obj_update_layout(screen);
    CHECK(lv_obj_get_x(scan) > 42 && lv_obj_get_x(scan) < 194);
    for (int i = 0; i < 250; ++i) { lv_tick_inc(20); lv_timer_handler(); }
    lv_obj_update_layout(screen);
    const int later = lv_obj_get_x(scan);
    for (int i = 0; i < 10; ++i) { lv_tick_inc(20); lv_timer_handler(); }
    lv_obj_update_layout(screen);
    CHECK(lv_obj_get_x(scan) != later);
    auto *other = lv_obj_create(nullptr);
    lv_screen_load(other);
    CHECK(lv_anim_get(scan, nullptr) == nullptr);
    lv_screen_load(screen);
    CHECK(lv_anim_get(scan, nullptr) != nullptr);
    lv_refr_now(display);
    ppm("phantom-boot-render.ppm");
    CHECK(framebuffer[0] == 0);
    // The animation is decorative and must not interfere with the programming-mode logo hide.
    lv_obj_set_hidden(logo, true);
    CHECK(lv_obj_has_flag(logo, LV_OBJ_FLAG_HIDDEN));
    const void *savedSource = lv_image_get_src(logo);
    phantom::styleBoot(screen, logo, button, arc, edition, version, false);
    CHECK(lv_image_get_src(logo) == savedSource);
    CHECK(lv_obj_get_child_count(logo) == 1);
    auto *exitButton=lv_button_create(screen);
    phantom::styleBluetoothMode(edition,version,exitButton,123456);
    phantom::styleBluetoothMode(edition,version,exitButton,123456);
    lv_obj_update_layout(screen);
    CHECK(lv_obj_get_child_count(exitButton)==1);
    CHECK(std::strcmp(lv_label_get_text(version),"KOPPLUNGS-PIN\n123456")==0);
    CHECK(std::strcmp(lv_label_get_text(lv_obj_get_child(exitButton,0)),"BLUETOOTH BEENDEN")==0);
    lv_area_t b,pin,title;
    lv_obj_get_coords(exitButton,&b);lv_obj_get_coords(version,&pin);lv_obj_get_coords(edition,&title);
    CHECK(title.y2<pin.y1&&pin.y2<b.y1&&b.y2<HEIGHT&&b.x1>=0&&b.x2<WIDTH);
    // Exercise the new live-status layout with an illustrative BLE name.
    lv_label_set_text_static(edition,"PHANTOM MESH | BLUETOOTH\nSUCHBAR\nHERR_1234");
    lv_obj_update_layout(screen);
    lv_obj_get_coords(edition,&title);lv_obj_get_coords(version,&pin);
    CHECK(title.y2<pin.y1);
    lv_refr_now(display);ppm("phantom-bluetooth-render.ppm");
    std::puts("PASS: Bluetooth pairing display, illustrative PIN, visible exit button and repeated style application");
    std::puts("PASS: branding, RGB565 logo, animated activity scan, unchanged version, click safety and custom-logo preservation");
    lv_deinit();
    return EXIT_SUCCESS;
}
